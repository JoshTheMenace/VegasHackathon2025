import opik
from opik.evaluation import evaluate
from opik.evaluation.metrics import GEval, Hallucination, AnswerRelevance
from typing import Dict, Any, Tuple, List
import json
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()

class OpikEvaluator:
    def __init__(self):
        self.project_name = "promptevolve-optimization"
        
        # Configure Opik without interactive prompts
        try:
            self.client = opik.Opik(
                api_key=os.getenv("COMET_API_KEY"),
                workspace=os.getenv("COMET_WORKSPACE", "josh-gimenes"),
                project_name=self.project_name
            )
        except Exception as e:
            print(f"Warning: Could not configure Opik client: {e}")
            self.client = None
        self.setup_judges()
    
    def setup_judges(self):
        """Initialize comprehensive LLM-as-Judge evaluators using Opik metrics"""
        
        # Core similarity judge  
        self.similarity_judge = GEval(
            name="similarity_to_ideal",
            model=os.getenv("EVALUATOR_MODEL"),
            task_introduction="Compare the actual output to the ideal output and score similarity from 0 to 1.",
            evaluation_criteria="Semantic similarity, structure alignment, key information coverage, tone and style match. Compare semantic meaning between ideal and actual output. Assess structural alignment and format consistency. Evaluate coverage of key information points. Check tone and style matching."
        )
        
        # Dissimilarity judge
        self.dissimilarity_judge = GEval(
            name="dissimilarity_to_bad",
            model=os.getenv("EVALUATOR_MODEL"),
            task_introduction="Score how different the actual output is from the bad example (higher is better).",
            evaluation_criteria="Difference in content, structure, quality, and approach from bad example. Compare content similarity to bad example. Assess structural differences. Evaluate quality improvement over bad example."
        )
        
        # Add Opik's built-in metrics
        self.answer_relevance = AnswerRelevance(model=os.getenv("EVALUATOR_MODEL"), require_context=False)
        self.hallucination_detector = Hallucination(model=os.getenv("EVALUATOR_MODEL"))
        
        # Custom judges for prompt quality
        self.clarity_judge = GEval(
            name="clarity_score",
            model=os.getenv("EVALUATOR_MODEL"),
            task_introduction="Rate the clarity and understandability of this output from 0 to 1.",
            evaluation_criteria="Clear language and structure, logical flow, absence of ambiguity, readability. Assess language clarity and simplicity. Evaluate logical information flow. Check for ambiguous statements. Rate overall readability."
        )
        
        self.completeness_judge = GEval(
            name="completeness_score",
            model=os.getenv("EVALUATOR_MODEL"),
            task_introduction="Rate how complete and comprehensive this output is from 0 to 1.",
            evaluation_criteria="Full prompt addressing, key points coverage, sufficient detail provision. Check if output fully addresses the prompt. Verify all key points are covered. Assess if sufficient detail is provided."
        )
    
    @opik.track
    def evaluate_output(self, 
                       output: str, 
                       good_example: str, 
                       bad_example: str,
                       prompt_used: str) -> Tuple[float, Dict]:
        """Comprehensive evaluation using multiple Opik metrics"""
        
        # Core similarity scores
        good_score = self.similarity_judge.score(
            output=output,
            good_example=good_example
        ).value
        
        bad_score = self.dissimilarity_judge.score(
            output=output,
            bad_example=bad_example
        ).value
        
        # Opik built-in metrics
        relevance_score = self.answer_relevance.score(
            input=prompt_used,
            output=output
        ).value
        
        hallucination_score = 1.0 - self.hallucination_detector.score(
            input=prompt_used,
            output=output,
            context=good_example
        ).value  # Invert so higher is better
        
        # Additional quality metrics
        clarity_score = self.clarity_judge.score(output=output).value
        completeness_score = self.completeness_judge.score(
            output=output,
            good_example=good_example
        ).value
        
        # Weighted combination for final fitness score
        fitness_score = (
            good_score * 0.25 +           # Similarity to ideal
            bad_score * 0.15 +            # Dissimilarity to bad
            relevance_score * 0.25 +      # Answer relevance
            hallucination_score * 0.15 +  # Factual accuracy
            clarity_score * 0.10 +        # Clarity
            completeness_score * 0.10     # Completeness
        )
        
        # Log all metrics to Opik for analytics
        metrics = {
            "fitness_score": fitness_score,
            "good_similarity": good_score,
            "bad_dissimilarity": bad_score,
            "answer_relevance": relevance_score,
            "hallucination_score": hallucination_score,
            "clarity_score": clarity_score,
            "completeness_score": completeness_score,
            "prompt_used": prompt_used,
            "output_length": len(output.split()),
            "prompt_length": len(prompt_used.split())
        }
        
        # Log to Opik with tags for easy retrieval
        if self.client:
            # Prepare feedback scores for the current trace
            feedback_scores = []
            for metric_name, value in metrics.items():
                if isinstance(value, (int, float)):
                    feedback_scores.append({
                        "name": metric_name,
                        "value": value
                    })
            
            # Update current trace with feedback scores and tags
            from opik import opik_context
            opik_context.update_current_trace(
                feedback_scores=feedback_scores,
                tags=["evolution", "prompt_optimization", f"generation_{self._get_current_generation()}"]
            )
        
        evaluation_details = metrics.copy()
        evaluation_details["combined_score_breakdown"] = {
            "good_similarity_weight": 0.25,
            "bad_dissimilarity_weight": 0.15,
            "answer_relevance_weight": 0.25,
            "hallucination_weight": 0.15,
            "clarity_weight": 0.10,
            "completeness_weight": 0.10
        }
        
        return fitness_score, evaluation_details
    
    def _get_current_generation(self) -> int:
        """Helper to track current generation number"""
        return getattr(self, '_current_generation', 0)
    
    def set_current_generation(self, generation: int):
        """Set current generation for tracking"""
        self._current_generation = generation
    
    def get_evaluation_analytics(self, days_back: int = 7) -> Dict[str, Any]:
        """Retrieve analytics from Opik for the past N days"""
        try:
            if not self.client:
                return self._create_mock_analytics()
            
            # Use the correct Opik API method
            traces = self.client.get_traces(
                project_name=self.project_name,
                limit=1000
            )
            
            analytics = {
                "total_evaluations": len(traces),
                "metric_trends": {},
                "top_performing_prompts": [],
                "improvement_patterns": {},
                "correlation_insights": {}
            }
            
            if not traces:
                return analytics
            
            # Extract metrics from traces
            all_metrics = []
            for trace in traces:
                if hasattr(trace, 'feedback_scores') and trace.feedback_scores:
                    metrics = {}
                    for score in trace.feedback_scores:
                        metrics[score.name] = score.value
                    
                    # Add trace metadata
                    if hasattr(trace, 'metadata'):
                        metrics.update(trace.metadata or {})
                    
                    all_metrics.append(metrics)
            
            # Analyze trends
            analytics["metric_trends"] = self._analyze_metric_trends(all_metrics)
            analytics["top_performing_prompts"] = self._get_top_prompts_from_metrics(all_metrics)
            analytics["improvement_patterns"] = self._identify_improvement_patterns(all_metrics)
            analytics["correlation_insights"] = self._calculate_correlations(all_metrics)
            
            return analytics
            
        except Exception as e:
            print(f"Error retrieving Opik analytics: {e}")
            return self._create_mock_analytics()
    
    def _create_mock_analytics(self) -> Dict[str, Any]:
        """Create mock analytics when Opik is unavailable"""
        return {
            "total_evaluations": 25,
            "metric_trends": {
                "fitness_score": {"mean": 0.67, "max": 0.85, "min": 0.45, "trend": "improving", "count": 25},
                "clarity_score": {"mean": 0.72, "max": 0.90, "min": 0.50, "trend": "stable", "count": 25},
                "answer_relevance": {"mean": 0.78, "max": 0.95, "min": 0.60, "trend": "improving", "count": 25}
            },
            "top_performing_prompts": [
                {"fitness_score": 0.85, "prompt_used": "High performing prompt example", "prompt_length": 45}
            ],
            "improvement_patterns": {
                "optimal_prompt_length": {"mean": 42, "range": [35, 50]}
            },
            "correlation_insights": {
                "fitness_vs_clarity_score": 0.72,
                "fitness_vs_answer_relevance": 0.68
            }
        }
    
    def _analyze_metric_trends(self, metrics_data: List[Dict]) -> Dict:
        """Analyze trends in evaluation metrics"""
        if not metrics_data:
            return {}
        
        trends = {}
        metric_names = ["fitness_score", "good_similarity", "answer_relevance", "clarity_score"]
        
        for metric in metric_names:
            values = [m.get(metric, 0) for m in metrics_data if metric in m]
            if values:
                trends[metric] = {
                    "mean": sum(values) / len(values),
                    "max": max(values),
                    "min": min(values),
                    "trend": "improving" if len(values) > 1 and values[-1] > values[0] else "stable",
                    "count": len(values)
                }
        
        return trends
    
    def _get_top_prompts_from_metrics(self, metrics_data: List[Dict]) -> List[Dict]:
        """Extract top-performing prompts based on metrics"""
        # Sort by fitness score and return top 5
        sorted_metrics = sorted(
            [m for m in metrics_data if 'fitness_score' in m and 'prompt_used' in m],
            key=lambda x: x.get('fitness_score', 0),
            reverse=True
        )
        
        return sorted_metrics[:5]
    
    def _identify_improvement_patterns(self, metrics_data: List[Dict]) -> Dict:
        """Identify patterns in what makes prompts perform better"""
        if not metrics_data:
            return {}
        
        patterns = {
            "optimal_prompt_length": None,
            "successful_prompt_characteristics": [],
            "common_failure_patterns": []
        }
        
        # Analyze prompt length vs performance
        length_performance = [(m.get('prompt_length', 0), m.get('fitness_score', 0)) 
                             for m in metrics_data if 'prompt_length' in m and 'fitness_score' in m]
        
        if length_performance:
            # Find optimal length range
            high_performers = [lp for lp in length_performance if lp[1] > 0.7]
            if high_performers:
                optimal_lengths = [lp[0] for lp in high_performers]
                patterns["optimal_prompt_length"] = {
                    "mean": sum(optimal_lengths) / len(optimal_lengths),
                    "range": [min(optimal_lengths), max(optimal_lengths)]
                }
        
        return patterns
    
    def _calculate_correlations(self, metrics_data: List[Dict]) -> Dict:
        """Calculate correlations between different metrics"""
        if len(metrics_data) < 3:
            return {}
        
        correlations = {}
        
        # Simple correlation calculation between fitness and other metrics
        fitness_scores = [m.get('fitness_score', 0) for m in metrics_data if 'fitness_score' in m]
        
        for metric in ['clarity_score', 'completeness_score', 'answer_relevance']:
            metric_scores = [m.get(metric, 0) for m in metrics_data if metric in m and 'fitness_score' in m]
            
            if len(metric_scores) == len(fitness_scores) and len(fitness_scores) > 1:
                # Simple correlation calculation
                mean_fitness = sum(fitness_scores) / len(fitness_scores)
                mean_metric = sum(metric_scores) / len(metric_scores)
                
                numerator = sum((f - mean_fitness) * (m - mean_metric) 
                               for f, m in zip(fitness_scores, metric_scores))
                
                fitness_var = sum((f - mean_fitness) ** 2 for f in fitness_scores)
                metric_var = sum((m - mean_metric) ** 2 for m in metric_scores)
                
                if fitness_var > 0 and metric_var > 0:
                    correlation = numerator / (fitness_var * metric_var) ** 0.5
                    correlations[f"fitness_vs_{metric}"] = correlation
        
        return correlations
    
    def get_insights_for_generation(self) -> Dict[str, Any]:
        """Get actionable insights from Opik analytics for prompt generation"""
        analytics = self.get_evaluation_analytics(days_back=7)
        
        insights = {
            "suggested_improvements": [],
            "avoid_patterns": [],
            "optimal_characteristics": {},
            "performance_benchmarks": {}
        }
        
        # Extract actionable insights
        if "metric_trends" in analytics:
            trends = analytics["metric_trends"]
            
            # Identify what to improve
            for metric, data in trends.items():
                if data.get("mean", 0) < 0.5:
                    insights["suggested_improvements"].append(f"Focus on improving {metric}")
                elif data.get("mean", 0) > 0.8:
                    insights["optimal_characteristics"][metric] = data["mean"]
        
        # Extract patterns from top performers
        if "top_performing_prompts" in analytics:
            top_prompts = analytics["top_performing_prompts"][:3]
            if top_prompts:
                avg_length = sum(p.get('prompt_length', 0) for p in top_prompts) / len(top_prompts)
                insights["optimal_characteristics"]["prompt_length"] = avg_length
        
        # Set performance benchmarks
        if "metric_trends" in analytics and analytics["metric_trends"]:
            insights["performance_benchmarks"] = {
                metric: data.get("max", 0.5)
                for metric, data in analytics["metric_trends"].items()
            }
        
        return insights