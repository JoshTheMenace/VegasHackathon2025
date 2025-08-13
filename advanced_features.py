from typing import Dict, List
import numpy as np
from evaluator import OpikEvaluator

class MultiObjectiveOptimizer:
    """Optimize for multiple criteria simultaneously"""
    
    def __init__(self, evaluator):
        self.evaluator = evaluator
        self.objectives = {
            'accuracy': 0.4,
            'conciseness': 0.2,
            'clarity': 0.2,
            'creativity': 0.2
        }
    
    def evaluate_multi_objective(self, output: str, references: Dict) -> float:
        """Evaluate across multiple objectives"""
        scores = {}
        
        # Implement specific evaluators for each objective
        scores['accuracy'] = self._evaluate_accuracy(output, references['good'])
        scores['conciseness'] = self._evaluate_conciseness(output)
        scores['clarity'] = self._evaluate_clarity(output)
        scores['creativity'] = self._evaluate_creativity(output, references['bad'])
        
        # Weighted combination
        final_score = sum(scores[obj] * weight 
                         for obj, weight in self.objectives.items())
        return final_score
    
    def _evaluate_accuracy(self, output: str, reference: str) -> float:
        """Evaluate factual accuracy against reference"""
        # Simplified scoring - could use more sophisticated methods
        return min(1.0, len(set(output.split()) & set(reference.split())) / len(set(reference.split())))
    
    def _evaluate_conciseness(self, output: str) -> float:
        """Evaluate conciseness (shorter is better within reason)"""
        word_count = len(output.split())
        # Optimal range: 20-100 words
        if 20 <= word_count <= 100:
            return 1.0
        elif word_count < 20:
            return word_count / 20
        else:
            return max(0.1, 100 / word_count)
    
    def _evaluate_clarity(self, output: str) -> float:
        """Evaluate clarity based on readability metrics"""
        # Simple metrics: sentence length, complex words
        sentences = output.split('.')
        avg_sentence_length = np.mean([len(s.split()) for s in sentences if s.strip()])
        
        # Optimal sentence length: 15-20 words
        if 15 <= avg_sentence_length <= 20:
            clarity_score = 1.0
        else:
            clarity_score = max(0.3, 1.0 - abs(avg_sentence_length - 17.5) / 17.5)
        
        return clarity_score
    
    def _evaluate_creativity(self, output: str, bad_example: str) -> float:
        """Evaluate creativity by measuring difference from bad example"""
        output_words = set(output.lower().split())
        bad_words = set(bad_example.lower().split())
        
        # More unique words = more creative
        unique_ratio = len(output_words - bad_words) / len(output_words) if output_words else 0
        return min(1.0, unique_ratio)

def adaptive_mutation_rate(generation: int, fitness_improvement: float) -> float:
    """Dynamically adjust mutation rate based on progress"""
    base_rate = 0.3
    
    # Increase mutation if stuck
    if fitness_improvement < 0.01:
        return min(0.8, base_rate * 2)
    
    # Decrease mutation if improving rapidly
    if fitness_improvement > 0.1:
        return max(0.1, base_rate * 0.5)
    
    # Gradual decrease over generations
    return base_rate * (1 - generation / 100)

class DiversityMaintainer:
    """Ensure population maintains genetic diversity"""
    
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
    
    def calculate_diversity(self, population: List[str]) -> float:
        """Calculate population diversity score"""
        if len(population) < 2:
            return 1.0
        
        similarities = []
        for i in range(len(population)):
            for j in range(i + 1, len(population)):
                sim = self._jaccard_similarity(population[i], population[j])
                similarities.append(sim)
        
        # Higher diversity = lower average similarity
        avg_similarity = np.mean(similarities)
        return 1.0 - avg_similarity
    
    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        """Calculate Jaccard similarity between two texts"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def enforce_diversity(self, population: List[str]) -> List[str]:
        """Remove similar prompts to maintain diversity"""
        diverse_population = [population[0]]  # Keep first prompt
        
        for prompt in population[1:]:
            is_diverse = True
            for existing in diverse_population:
                if self._jaccard_similarity(prompt, existing) > self.similarity_threshold:
                    is_diverse = False
                    break
            
            if is_diverse:
                diverse_population.append(prompt)
        
        return diverse_population