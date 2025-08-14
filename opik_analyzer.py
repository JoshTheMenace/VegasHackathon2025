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
    
    def _calculate_length_correlation(self, prompts: List[Dict]) -> Dict:
        """Calculate correlation between prompt length and performance"""
        if not prompts:
            return {}
        
        lengths = []
        scores = []
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "")
            lengths.append(len(text.split()))
            scores.append(prompt.get("fitness_score", 0))
        
        if len(lengths) < 2:
            return {"correlation": 0, "trend": "insufficient_data"}
        
        correlation = np.corrcoef(lengths, scores)[0, 1] if len(lengths) > 1 else 0
        return {
            "correlation": float(correlation) if not np.isnan(correlation) else 0,
            "trend": "positive" if correlation > 0.1 else "negative" if correlation < -0.1 else "neutral",
            "avg_length": np.mean(lengths),
            "length_range": [min(lengths), max(lengths)]
        }
    
    def _detect_plateaus(self, trends: Dict) -> List[Dict]:
        """Detect periods where performance plateaued"""
        plateaus = []
        fitness_trend = trends.get("fitness_score", {})
        
        if fitness_trend.get("trend") == "stable":
            plateaus.append({
                "type": "fitness_plateau",
                "duration": "current",
                "avg_score": fitness_trend.get("mean", 0)
            })
        
        return plateaus
    
    def _identify_breakthroughs(self, trends: Dict) -> List[Dict]:
        """Identify significant performance improvements"""
        breakthroughs = []
        
        for metric, data in trends.items():
            if isinstance(data, dict) and data.get("trend") == "improving":
                improvement = data.get("mean", 0) - data.get("min", 0)
                if improvement > 0.2:  # 20% improvement threshold
                    breakthroughs.append({
                        "metric": metric,
                        "improvement": improvement,
                        "current_score": data.get("mean", 0)
                    })
        
        return breakthroughs
    
    def _analyze_instruction_patterns(self, prompts: List[Dict]) -> Dict:
        """Analyze instruction patterns in successful prompts"""
        instruction_words = ["please", "describe", "explain", "analyze", "create", "generate", "write", "provide"]
        
        patterns = {
            "instruction_frequency": {},
            "instruction_placement": "mixed",
            "imperative_ratio": 0
        }
        
        if not prompts:
            return patterns
        
        for word in instruction_words:
            count = sum(1 for p in prompts if word in p.get("prompt_used", "").lower())
            patterns["instruction_frequency"][word] = count / len(prompts)
        
        return patterns
    
    def _analyze_formatting_patterns(self, prompts: List[Dict]) -> Dict:
        """Analyze formatting patterns in successful prompts"""
        formatting = {
            "bullet_points": 0,
            "numbered_lists": 0,
            "line_breaks": 0,
            "capitalization": "mixed"
        }
        
        if not prompts:
            return formatting
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "")
            if "•" in text or "-" in text:
                formatting["bullet_points"] += 1
            if any(char.isdigit() and text[i+1:i+2] == "." for i, char in enumerate(text[:-1])):
                formatting["numbered_lists"] += 1
            formatting["line_breaks"] += text.count("\n")
        
        # Normalize by prompt count
        for key in ["bullet_points", "numbered_lists", "line_breaks"]:
            formatting[key] = formatting[key] / len(prompts)
        
        return formatting
    
    def _extract_semantic_themes(self, prompts: List[Dict]) -> List[str]:
        """Extract semantic themes from successful prompts"""
        all_text = " ".join([p.get("prompt_used", "") for p in prompts])
        words = re.findall(r'\b\w+\b', all_text.lower())
        
        # Simple theme extraction based on word frequency
        word_counts = Counter(words)
        
        # Filter out common words and get themes
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
        themes = [word for word, count in word_counts.most_common(10) 
                 if word not in stop_words and len(word) > 3]
        
        return themes[:5]  # Top 5 themes
    
    def _analyze_vocabulary_complexity(self, prompts: List[Dict]) -> Dict:
        """Analyze vocabulary complexity in successful prompts"""
        if not prompts:
            return {}
        
        all_words = []
        for prompt in prompts:
            words = re.findall(r'\b\w+\b', prompt.get("prompt_used", "").lower())
            all_words.extend(words)
        
        unique_words = set(all_words)
        avg_word_length = np.mean([len(word) for word in all_words]) if all_words else 0
        
        return {
            "vocabulary_diversity": len(unique_words) / len(all_words) if all_words else 0,
            "avg_word_length": avg_word_length,
            "total_unique_words": len(unique_words),
            "complexity_score": avg_word_length * (len(unique_words) / len(all_words)) if all_words else 0
        }
    
    def _analyze_sentence_patterns(self, prompts: List[Dict]) -> Dict:
        """Analyze sentence patterns in successful prompts"""
        if not prompts:
            return {}
        
        sentence_lengths = []
        question_count = 0
        total_sentences = 0
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "")
            sentences = [s.strip() for s in text.split('.') if s.strip()]
            sentence_lengths.extend([len(s.split()) for s in sentences])
            question_count += text.count('?')
            total_sentences += len(sentences)
        
        return {
            "avg_sentence_length": np.mean(sentence_lengths) if sentence_lengths else 0,
            "avg_sentences": total_sentences / len(prompts) if prompts else 0,
            "question_ratio": question_count / total_sentences if total_sentences else 0,
            "sentence_length_variance": np.var(sentence_lengths) if sentence_lengths else 0
        }
    
    def _analyze_question_patterns(self, prompts: List[Dict]) -> Dict:
        """Analyze question patterns in successful prompts"""
        question_words = ["what", "how", "why", "when", "where", "which", "who"]
        
        patterns = {
            "question_frequency": {},
            "total_questions": 0,
            "question_types": {}
        }
        
        if not prompts:
            return patterns
        
        total_questions = 0
        for prompt in prompts:
            text = prompt.get("prompt_used", "").lower()
            total_questions += text.count('?')
            
            for word in question_words:
                patterns["question_frequency"][word] = patterns["question_frequency"].get(word, 0) + text.count(word)
        
        patterns["total_questions"] = total_questions / len(prompts)
        
        return patterns
    
    def _analyze_directive_patterns(self, prompts: List[Dict]) -> Dict:
        """Analyze directive patterns in successful prompts"""
        directive_words = ["must", "should", "will", "need", "require", "ensure", "make sure"]
        
        patterns = {
            "directive_frequency": {},
            "imperative_count": 0
        }
        
        if not prompts:
            return patterns
        
        for word in directive_words:
            count = sum(1 for p in prompts if word in p.get("prompt_used", "").lower())
            patterns["directive_frequency"][word] = count / len(prompts)
        
        return patterns
    
    def _analyze_tone_characteristics(self, prompts: List[Dict]) -> Dict:
        """Analyze tone characteristics in successful prompts"""
        formal_indicators = ["please", "kindly", "would you", "could you"]
        casual_indicators = ["just", "simply", "go ahead", "ok"]
        
        characteristics = {
            "formality_score": 0,
            "politeness_indicators": 0,
            "directness_score": 0
        }
        
        if not prompts:
            return characteristics
        
        formal_count = 0
        casual_count = 0
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "").lower()
            formal_count += sum(1 for indicator in formal_indicators if indicator in text)
            casual_count += sum(1 for indicator in casual_indicators if indicator in text)
        
        total_indicators = formal_count + casual_count
        if total_indicators > 0:
            characteristics["formality_score"] = formal_count / total_indicators
        
        return characteristics
    
    def _analyze_section_lengths(self, prompts: List[Dict]) -> Dict:
        """Analyze section length patterns in successful prompts"""
        section_patterns = {
            "avg_sections": 0,
            "section_length_distribution": [],
            "has_clear_sections": 0
        }
        
        if not prompts:
            return section_patterns
        
        section_counts = []
        clear_sections = 0
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "")
            # Simple section detection based on line breaks or numbered points
            sections = text.split('\n\n') if '\n\n' in text else [text]
            section_counts.append(len(sections))
            
            if len(sections) > 1 or any(char.isdigit() and text[i+1:i+2] == "." for i, char in enumerate(text[:-1])):
                clear_sections += 1
        
        section_patterns["avg_sections"] = np.mean(section_counts) if section_counts else 1
        section_patterns["has_clear_sections"] = clear_sections / len(prompts)
        
        return section_patterns
    
    def _calculate_verbosity_efficiency(self, prompts: List[Dict]) -> Dict:
        """Calculate how efficiently prompts use words relative to performance"""
        if not prompts:
            return {}
        
        word_counts = []
        scores = []
        
        for prompt in prompts:
            text = prompt.get("prompt_used", "")
            word_counts.append(len(text.split()))
            scores.append(prompt.get("fitness_score", 0))
        
        if not word_counts:
            return {}
        
        # Calculate efficiency as score per word
        efficiency_scores = [score / max(count, 1) for score, count in zip(scores, word_counts)]
        
        return {
            "avg_efficiency": np.mean(efficiency_scores),
            "optimal_word_count": word_counts[np.argmax(efficiency_scores)] if efficiency_scores else 0,
            "efficiency_variance": np.var(efficiency_scores)
        }
    
    def _analyze_cluster_performance(self, clusters: List[List[Dict]]) -> List[Dict]:
        """Analyze performance of different semantic clusters"""
        cluster_performance = []
        
        for i, cluster in enumerate(clusters):
            if not cluster:
                continue
                
            scores = [p.get("fitness_score", 0) for p in cluster]
            cluster_performance.append({
                "cluster_id": i,
                "size": len(cluster),
                "avg_performance": np.mean(scores) if scores else 0,
                "performance_variance": np.var(scores) if scores else 0,
                "best_score": max(scores) if scores else 0
            })
        
        return cluster_performance
    
    def _get_cluster_representatives(self, clusters: List[List[Dict]]) -> List[Dict]:
        """Get representative prompts from each cluster"""
        representatives = []
        
        for cluster in clusters:
            if not cluster:
                continue
                
            # Find prompt with highest fitness in cluster
            best_prompt = max(cluster, key=lambda p: p.get("fitness_score", 0))
            representatives.append({
                "prompt": best_prompt.get("prompt_used", ""),
                "score": best_prompt.get("fitness_score", 0),
                "cluster_size": len(cluster)
            })
        
        return representatives
    
    def _analyze_cluster_characteristics(self, clusters: List[List[Dict]]) -> Dict:
        """Analyze characteristics of semantic clusters"""
        if not clusters:
            return {}
        
        characteristics = {
            "avg_cluster_size": np.mean([len(cluster) for cluster in clusters]),
            "cluster_cohesion": [],
            "dominant_themes": []
        }
        
        # Analyze each cluster
        for cluster in clusters:
            if len(cluster) < 2:
                continue
                
            # Simple cohesion measure based on word overlap
            all_words = []
            for prompt in cluster:
                words = set(prompt.get("prompt_used", "").lower().split())
                all_words.append(words)
            
            if len(all_words) > 1:
                # Calculate average pairwise overlap
                overlaps = []
                for i in range(len(all_words)):
                    for j in range(i+1, len(all_words)):
                        overlap = len(all_words[i] & all_words[j]) / len(all_words[i] | all_words[j])
                        overlaps.append(overlap)
                
                characteristics["cluster_cohesion"].append(np.mean(overlaps) if overlaps else 0)
        
        return characteristics
    
    def _estimate_convergence_time(self, analytics: Dict) -> str:
        """Estimate time to convergence based on current trends"""
        trends = analytics.get("metric_trends", {})
        fitness_trend = trends.get("fitness_score", {})
        
        if fitness_trend.get("trend") == "improving":
            current_mean = fitness_trend.get("mean", 0)
            if current_mean > 0.8:
                return "near_convergence"
            elif current_mean > 0.6:
                return "moderate_progress"
            else:
                return "early_stage"
        else:
            return "unknown"
    
    def _detect_performance_cycles(self, analytics: Dict) -> List[Dict]:
        """Detect cyclical patterns in performance"""
        # Simplified implementation - would need historical data for real cycle detection
        return [{"type": "insufficient_data", "message": "Need more historical data for cycle detection"}]
    
    def _calculate_improvement_velocity(self, analytics: Dict) -> float:
        """Calculate rate of improvement"""
        trends = analytics.get("metric_trends", {})
        fitness_trend = trends.get("fitness_score", {})
        
        if fitness_trend.get("trend") == "improving":
            current_mean = fitness_trend.get("mean", 0)
            min_score = fitness_trend.get("min", 0)
            return max(0, current_mean - min_score)
        
        return 0.0
    
    def _analyze_generation_effectiveness(self, analytics: Dict) -> Dict:
        """Analyze effectiveness of different generation sizes"""
        return {
            "recommended_size": 10,
            "efficiency_score": 0.7,
            "size_performance_correlation": "moderate"
        }
    
    def _analyze_metric_interdependencies(self, analytics: Dict) -> Dict:
        """Analyze how different metrics relate to each other"""
        correlations = analytics.get("correlation_insights", {})
        
        interdependencies = {
            "strong_correlations": [],
            "weak_correlations": [],
            "metric_clusters": []
        }
        
        # Extract correlation information
        for metric_pair, correlation in correlations.items():
            if isinstance(correlation, (int, float)):
                if abs(correlation) > 0.7:
                    interdependencies["strong_correlations"].append({
                        "metrics": metric_pair,
                        "correlation": correlation
                    })
                elif abs(correlation) > 0.3:
                    interdependencies["weak_correlations"].append({
                        "metrics": metric_pair,
                        "correlation": correlation
                    })
        
        return interdependencies
    
    def _calculate_feature_importance(self, analytics: Dict) -> Dict:
        """Calculate importance of different prompt features"""
        return {
            "length": 0.3,
            "clarity": 0.4,
            "specificity": 0.2,
            "examples": 0.1
        }
    
    def _identify_performance_predictors(self, analytics: Dict) -> List[str]:
        """Identify features that predict high performance"""
        predictors = []
        
        trends = analytics.get("metric_trends", {})
        
        # High clarity predicts good performance
        if trends.get("clarity_score", {}).get("mean", 0) > 0.7:
            predictors.append("high_clarity_score")
        
        # Good relevance predicts success
        if trends.get("answer_relevance", {}).get("mean", 0) > 0.7:
            predictors.append("high_relevance_score")
        
        return predictors
    
    def _suggest_optimization_priorities(self, analytics: Dict) -> List[str]:
        """Suggest optimization priorities based on current performance"""
        priorities = []
        trends = analytics.get("metric_trends", {})
        
        # Check which metrics need improvement
        for metric, data in trends.items():
            if isinstance(data, dict) and data.get("mean", 1) < 0.6:
                priorities.append(f"improve_{metric}")
        
        if not priorities:
            priorities.append("fine_tune_existing_performance")
        
        return priorities