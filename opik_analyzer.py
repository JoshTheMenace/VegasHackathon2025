from typing import Dict, List, Any, Tuple
import json
from datetime import datetime, timedelta
import numpy as np
from collections import defaultdict, Counter
import re

class OpikAnalyzer:
    """Advanced analytics for extracting patterns from Opik evaluation data"""
    
    def __init__(self, opik_evaluator):
        self.evaluator = opik_evaluator
        self.pattern_cache = {}
    
    def analyze_prompt_evolution_patterns(self, days_back: int = 14) -> Dict[str, Any]:
        """Comprehensive analysis of how prompts evolve and what works"""
        analytics = self.evaluator.get_evaluation_analytics(days_back)
        
        patterns = {
            "evolutionary_trends": self._analyze_evolutionary_trends(analytics),
            "success_patterns": self._identify_success_patterns(analytics),
            "failure_patterns": self._identify_failure_patterns(analytics),
            "linguistic_patterns": self._analyze_linguistic_patterns(analytics),
            "length_optimization": self._analyze_length_patterns(analytics),
            "semantic_clusters": self._identify_semantic_clusters(analytics),
            "temporal_insights": self._analyze_temporal_patterns(analytics),
            "metric_correlations": self._advanced_correlation_analysis(analytics)
        }
        
        return patterns
    
    def _analyze_evolutionary_trends(self, analytics: Dict) -> Dict:
        """Analyze how fitness evolves over generations"""
        if not analytics.get("metric_trends"):
            return {}
        
        trends = analytics["metric_trends"]
        
        evolution_analysis = {
            "fitness_trajectory": self._calculate_trajectory(trends.get("fitness_score", {})),
            "convergence_speed": self._calculate_convergence_speed(trends),
            "plateau_detection": self._detect_plateaus(trends),
            "breakthrough_moments": self._identify_breakthroughs(trends)
        }
        
        return evolution_analysis
    
    def _identify_success_patterns(self, analytics: Dict) -> Dict:
        """Extract patterns from high-performing prompts"""
        top_prompts = analytics.get("top_performing_prompts", [])
        
        if not top_prompts:
            return {}
        
        success_patterns = {
            "common_phrases": self._extract_common_phrases(top_prompts),
            "structural_patterns": self._analyze_prompt_structure(top_prompts),
            "instruction_patterns": self._analyze_instruction_patterns(top_prompts),
            "formatting_patterns": self._analyze_formatting_patterns(top_prompts),
            "semantic_themes": self._extract_semantic_themes(top_prompts)
        }
        
        return success_patterns
    
    def _identify_failure_patterns(self, analytics: Dict) -> Dict:
        """Extract patterns from low-performing prompts"""
        # This would require access to low-performing prompts
        # For now, we'll infer from metrics
        
        failure_indicators = {
            "low_clarity_indicators": [],
            "poor_relevance_patterns": [],
            "completion_issues": [],
            "common_mistakes": []
        }
        
        # Analyze metric trends to identify failure patterns
        trends = analytics.get("metric_trends", {})
        
        if trends.get("clarity_score", {}).get("mean", 1) < 0.5:
            failure_indicators["low_clarity_indicators"].append("Complex sentence structures")
            failure_indicators["low_clarity_indicators"].append("Ambiguous instructions")
        
        if trends.get("answer_relevance", {}).get("mean", 1) < 0.6:
            failure_indicators["poor_relevance_patterns"].append("Vague task definitions")
            failure_indicators["poor_relevance_patterns"].append("Missing context")
        
        return failure_indicators
    
    def _analyze_linguistic_patterns(self, analytics: Dict) -> Dict:
        """Analyze linguistic characteristics of successful prompts"""
        top_prompts = analytics.get("top_performing_prompts", [])
        
        if not top_prompts:
            return {}
        
        linguistic_analysis = {
            "vocabulary_complexity": self._analyze_vocabulary_complexity(top_prompts),
            "sentence_patterns": self._analyze_sentence_patterns(top_prompts),
            "question_patterns": self._analyze_question_patterns(top_prompts),
            "directive_patterns": self._analyze_directive_patterns(top_prompts),
            "tone_characteristics": self._analyze_tone_characteristics(top_prompts)
        }
        
        return linguistic_analysis
    
    def _analyze_length_patterns(self, analytics: Dict) -> Dict:
        """Analyze optimal prompt length patterns"""
        improvement_patterns = analytics.get("improvement_patterns", {})
        top_prompts = analytics.get("top_performing_prompts", [])
        
        length_analysis = {
            "optimal_range": improvement_patterns.get("optimal_prompt_length"),
            "length_performance_correlation": self._calculate_length_correlation(top_prompts),
            "section_length_patterns": self._analyze_section_lengths(top_prompts),
            "verbosity_efficiency": self._calculate_verbosity_efficiency(top_prompts)
        }
        
        return length_analysis
    
    def _identify_semantic_clusters(self, analytics: Dict) -> Dict:
        """Group prompts by semantic similarity and analyze cluster performance"""
        top_prompts = analytics.get("top_performing_prompts", [])
        
        if len(top_prompts) < 3:
            return {}
        
        # Simple clustering based on common words and phrases
        clusters = self._simple_semantic_clustering(top_prompts)
        
        cluster_analysis = {
            "cluster_count": len(clusters),
            "cluster_performance": self._analyze_cluster_performance(clusters),
            "representative_prompts": self._get_cluster_representatives(clusters),
            "cluster_characteristics": self._analyze_cluster_characteristics(clusters)
        }
        
        return cluster_analysis
    
    def _analyze_temporal_patterns(self, analytics: Dict) -> Dict:
        """Analyze how performance changes over time"""
        temporal_patterns = {
            "time_to_convergence": self._estimate_convergence_time(analytics),
            "performance_cycles": self._detect_performance_cycles(analytics),
            "improvement_velocity": self._calculate_improvement_velocity(analytics),
            "optimal_generation_size": self._analyze_generation_effectiveness(analytics)
        }
        
        return temporal_patterns
    
    def _advanced_correlation_analysis(self, analytics: Dict) -> Dict:
        """Advanced correlation analysis between different metrics"""
        correlations = analytics.get("correlation_insights", {})
        
        advanced_correlations = {
            "metric_interdependencies": self._analyze_metric_interdependencies(analytics),
            "feature_importance": self._calculate_feature_importance(analytics),
            "performance_predictors": self._identify_performance_predictors(analytics),
            "optimization_priorities": self._suggest_optimization_priorities(analytics)
        }
        
        return advanced_correlations
    
    # Helper methods for pattern analysis
    
    def _extract_common_phrases(self, prompts: List[Dict]) -> List[Tuple[str, int]]:
        """Extract common phrases from successful prompts"""
        all_text = " ".join([p.get("prompt_used", "") for p in prompts])
        
        # Extract 2-4 word phrases
        words = re.findall(r'\b\w+\b', all_text.lower())
        phrases = []
        
        for i in range(len(words) - 1):
            phrases.append(" ".join(words[i:i+2]))
        for i in range(len(words) - 2):
            phrases.append(" ".join(words[i:i+3]))
        
        phrase_counts = Counter(phrases)
        return phrase_counts.most_common(10)
    
    def _analyze_prompt_structure(self, prompts: List[Dict]) -> Dict:
        """Analyze structural patterns in prompts"""
        structures = {
            "avg_sentences": 0,
            "common_sections": [],
            "instruction_placement": {},
            "example_usage": 0
        }
        
        if not prompts:
            return structures
        
        sentence_counts = []
        has_examples = 0
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "")
            sentences = text.split('.')
            sentence_counts.append(len(sentences))
            
            if "example" in text.lower() or "for instance" in text.lower():
                has_examples += 1
        
        structures["avg_sentences"] = np.mean(sentence_counts) if sentence_counts else 0
        structures["example_usage"] = has_examples / len(prompts) if prompts else 0
        
        return structures
    
    def _simple_semantic_clustering(self, prompts: List[Dict]) -> List[List[Dict]]:
        """Simple clustering based on word overlap"""
        if len(prompts) < 2:
            return [prompts]
        
        clusters = []
        used_indices = set()
        
        for i, prompt1 in enumerate(prompts):
            if i in used_indices:
                continue
            
            cluster = [prompt1]
            used_indices.add(i)
            
            text1 = set(prompt1.get("prompt_used", "").lower().split())
            
            for j, prompt2 in enumerate(prompts[i+1:], i+1):
                if j in used_indices:
                    continue
                
                text2 = set(prompt2.get("prompt_used", "").lower().split())
                overlap = len(text1 & text2) / len(text1 | text2) if text1 or text2 else 0
                
                if overlap > 0.3:  # 30% word overlap threshold
                    cluster.append(prompt2)
                    used_indices.add(j)
            
            clusters.append(cluster)
        
        return clusters
    
    def _calculate_trajectory(self, fitness_data: Dict) -> str:
        """Calculate if fitness is improving, stable, or declining"""
        if not fitness_data:
            return "unknown"
        
        trend = fitness_data.get("trend", "stable")
        mean_score = fitness_data.get("mean", 0)
        
        if trend == "improving" and mean_score > 0.7:
            return "strong_improvement"
        elif trend == "improving":
            return "moderate_improvement"
        elif mean_score > 0.8:
            return "high_performance_stable"
        else:
            return "needs_improvement"
    
    def _calculate_convergence_speed(self, trends: Dict) -> str:
        """Estimate how quickly the system converges"""
        fitness_trend = trends.get("fitness_score", {})
        count = fitness_trend.get("count", 0)
        
        if count < 5:
            return "insufficient_data"
        elif count < 10:
            return "fast_convergence"
        elif count < 20:
            return "moderate_convergence"
        else:
            return "slow_convergence"
    
    def get_actionable_insights(self, patterns: Dict) -> Dict[str, List[str]]:
        """Convert pattern analysis into actionable insights for prompt generation"""
        insights = {
            "immediate_actions": [],
            "strategic_improvements": [],
            "avoid_patterns": [],
            "optimization_focus": []
        }
        
        # Extract immediate actions from success patterns
        success_patterns = patterns.get("success_patterns", {})
        if success_patterns.get("common_phrases"):
            top_phrases = [phrase for phrase, count in success_patterns["common_phrases"][:3]]
            insights["immediate_actions"].append(f"Incorporate these successful phrases: {', '.join(top_phrases)}")
        
        # Strategic improvements from linguistic patterns
        linguistic = patterns.get("linguistic_patterns", {})
        if linguistic.get("sentence_patterns", {}).get("avg_sentences", 0) > 0:
            avg_sentences = linguistic["sentence_patterns"]["avg_sentences"]
            insights["strategic_improvements"].append(f"Target ~{avg_sentences:.0f} sentences per prompt")
        
        # Length optimization
        length_patterns = patterns.get("length_optimization", {})
        if length_patterns.get("optimal_range"):
            optimal = length_patterns["optimal_range"]
            insights["optimization_focus"].append(f"Optimize prompt length to {optimal['range'][0]:.0f}-{optimal['range'][1]:.0f} words")
        
        # Failure patterns to avoid
        failure_patterns = patterns.get("failure_patterns", {})
        for category, issues in failure_patterns.items():
            if issues:
                insights["avoid_patterns"].extend(issues)
        
        return insights
    
    def generate_evolution_recommendations(self, generation: int, patterns: Dict) -> Dict[str, Any]:
        """Generate specific recommendations for the next generation"""
        recommendations = {
            "mutation_priorities": [],
            "crossover_strategies": [],
            "guided_generation_focus": [],
            "population_adjustments": {},
            "evaluation_focus": []
        }
        
        # Analyze current performance trajectory
        evolutionary_trends = patterns.get("evolutionary_trends", {})
        trajectory = evolutionary_trends.get("fitness_trajectory", "unknown")
        
        if trajectory == "needs_improvement":
            recommendations["mutation_priorities"] = ["rephrase_clarity", "restructure", "add_constraints"]
            recommendations["population_adjustments"]["mutation_rate"] = 0.6
        elif trajectory == "high_performance_stable":
            recommendations["guided_generation_focus"] = ["fine_tuning", "edge_case_optimization"]
            recommendations["population_adjustments"]["elite_size"] = 3
        
        # Success pattern recommendations
        success_patterns = patterns.get("success_patterns", {})
        if success_patterns.get("structural_patterns"):
            struct = success_patterns["structural_patterns"]
            if struct.get("example_usage", 0) > 0.7:
                recommendations["crossover_strategies"].append("prioritize_examples")
        
        return recommendations