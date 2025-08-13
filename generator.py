import anthropic
from typing import List, Dict, Optional
import random
import json
import os
from dotenv import load_dotenv

load_dotenv()

POPULATION_SIZE = int(os.getenv("POPULATION_SIZE", 10))
ELITE_SIZE = int(os.getenv("ELITE_SIZE", 2))

class PromptGenerator:
    def __init__(self, weaviate_manager, opik_evaluator=None):
        self.client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.model = os.getenv("GENERATOR_MODEL")
        self.weaviate = weaviate_manager
        self.opik_evaluator = opik_evaluator  # For accessing Opik analytics
        self.generation_insights = {}  # Cache insights per generation
        
    def generate_initial_population(self, seed_prompt: str, size: int) -> List[str]:
        """Generate initial prompt population from seed"""
        population = [seed_prompt]  # Include original
        
        # Generate variations
        for i in range(size - 1):
            variation = self._mutate_prompt(seed_prompt, mutation_type="initial")
            population.append(variation)
        
        return population
    
    def evolve_population(self, 
                         current_population: List[Dict],
                         generation: int) -> List[str]:
        """Generate next generation using evolutionary operators enhanced by Opik insights"""
        new_population = []
        
        # Get Opik insights for this generation
        opik_insights = self._get_opik_insights(generation)
        
        # Get inspiration from both Weaviate memory and Opik analytics
        top_historical = self.weaviate.get_top_prompts(k=3)
        
        # Elite selection (keep best performers)
        elite = sorted(current_population, 
                      key=lambda x: x['fitness_score'], 
                      reverse=True)[:ELITE_SIZE]
        new_population.extend([p['prompt'] for p in elite])
        
        # Generate new candidates using Opik-informed strategies
        while len(new_population) < POPULATION_SIZE:
            # Choose operator based on Opik insights
            operator = self._choose_operator_by_insights(opik_insights)
            
            if operator == 'mutation':
                parent = random.choice(current_population)
                child = self._opik_informed_mutation(parent['prompt'], opik_insights)
            elif operator == 'crossover':
                parent1 = random.choice(current_population)
                parent2 = random.choice(current_population)
                child = self._opik_informed_crossover(parent1['prompt'], parent2['prompt'], opik_insights)
            elif operator == 'guided':
                if top_historical:
                    child = self._opik_guided_generation(current_population[0]['prompt'], 
                                                        top_historical, opik_insights)
                else:
                    child = self._opik_informed_mutation(current_population[0]['prompt'], opik_insights)
            else:  # fallback to traditional methods
                if top_historical:
                    child = self._guided_generation(current_population[0]['prompt'], top_historical)
                else:
                    child = self._mutate_prompt(current_population[0]['prompt'])
            
            new_population.append(child)
        
        return new_population
    
    def _get_opik_insights(self, generation: int) -> Dict:
        """Get cached or fresh Opik insights for informed generation"""
        if generation in self.generation_insights:
            return self.generation_insights[generation]
        
        if self.opik_evaluator:
            insights = self.opik_evaluator.get_insights_for_generation()
            self.generation_insights[generation] = insights
            return insights
        
        return {"suggested_improvements": [], "optimal_characteristics": {}, "performance_benchmarks": {}}
    
    def _choose_operator_by_insights(self, insights: Dict) -> str:
        """Choose evolutionary operator based on Opik insights"""
        # Default probabilities
        probabilities = {
            'mutation': 0.4,
            'crossover': 0.3,
            'guided': 0.3
        }
        
        # Adjust based on insights
        if insights.get("suggested_improvements"):
            # If we need improvements, favor mutation and guided generation
            probabilities['mutation'] = 0.5
            probabilities['guided'] = 0.4
            probabilities['crossover'] = 0.1
        
        if len(insights.get("optimal_characteristics", {})) > 2:
            # If we have good patterns, favor guided generation
            probabilities['guided'] = 0.5
            probabilities['mutation'] = 0.3
            probabilities['crossover'] = 0.2
        
        # Random selection based on adjusted probabilities
        rand = random.random()
        if rand < probabilities['mutation']:
            return 'mutation'
        elif rand < probabilities['mutation'] + probabilities['crossover']:
            return 'crossover'
        else:
            return 'guided'
    
    def _opik_informed_mutation(self, prompt: str, insights: Dict) -> str:
        """Apply mutation informed by Opik analytics"""
        # Determine mutation type based on insights
        mutation_type = self._select_mutation_type_by_insights(insights)
        
        # Get specific guidance from insights
        guidance = self._extract_mutation_guidance(insights, mutation_type)
        
        mutation_prompt = f"""
        Apply a {mutation_type} mutation to this prompt based on performance analytics insights.
        
        Original prompt: {prompt}
        
        Analytics Insights:
        {guidance}
        
        Specific improvements needed: {', '.join(insights.get('suggested_improvements', []))}
        
        Optimal characteristics to maintain: {json.dumps(insights.get('optimal_characteristics', {}), indent=2)}
        
        Mutation instructions:
        - {mutation_type}: Follow the analytics guidance above
        - Incorporate the optimal characteristics identified
        - Address the specific improvement areas mentioned
        - Maintain elements that correlate with high performance
        
        Return ONLY the mutated prompt, no explanation.
        """
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": mutation_prompt}]
        )
        
        return response.content[0].text.strip()
    
    def _opik_informed_crossover(self, prompt1: str, prompt2: str, insights: Dict) -> str:
        """Combine prompts using Opik insights"""
        crossover_prompt = f"""
        Combine the best elements of these two prompts based on performance analytics insights.
        
        Prompt 1: {prompt1}
        Prompt 2: {prompt2}
        
        Analytics Insights:
        - Optimal characteristics to prioritize: {json.dumps(insights.get('optimal_characteristics', {}), indent=2)}
        - Performance benchmarks to target: {json.dumps(insights.get('performance_benchmarks', {}), indent=2)}
        - Areas needing improvement: {', '.join(insights.get('suggested_improvements', []))}
        
        Instructions:
        1. Identify which elements from each prompt align with the optimal characteristics
        2. Combine them while targeting the performance benchmarks
        3. Ensure the result addresses the improvement areas
        4. Create a cohesive, effective hybrid prompt
        
        Return ONLY the combined prompt.
        """
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": crossover_prompt}]
        )
        
        return response.content[0].text.strip()
    
    def _opik_guided_generation(self, base_prompt: str, historical_best: List[Dict], insights: Dict) -> str:
        """Generate prompt guided by both historical data and Opik insights"""
        examples = "\n".join([f"- {p['prompt_text']} (score: {p['fitness_score']})" 
                             for p in historical_best])
        
        guided_prompt = f"""
        Generate an improved version of this prompt using both historical successes and real-time analytics insights.
        
        Current prompt: {base_prompt}
        
        High-performing historical examples:
        {examples}
        
        Current Analytics Insights:
        - Optimal characteristics: {json.dumps(insights.get('optimal_characteristics', {}), indent=2)}
        - Performance benchmarks: {json.dumps(insights.get('performance_benchmarks', {}), indent=2)}
        - Suggested improvements: {', '.join(insights.get('suggested_improvements', []))}
        - Patterns to avoid: {', '.join(insights.get('avoid_patterns', []))}
        
        Instructions:
        1. Learn from the patterns in high-performing historical examples
        2. Incorporate the optimal characteristics identified by analytics
        3. Target or exceed the performance benchmarks
        4. Address all suggested improvement areas
        5. Avoid the negative patterns identified
        6. Create a prompt that synthesizes these learnings
        
        Return ONLY the new optimized prompt.
        """
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=600,
            messages=[{"role": "user", "content": guided_prompt}]
        )
        
        return response.content[0].text.strip()
    
    def _select_mutation_type_by_insights(self, insights: Dict) -> str:
        """Select mutation type based on what needs improvement"""
        improvements = insights.get('suggested_improvements', [])
        
        # Map improvement areas to mutation types
        improvement_mapping = {
            'clarity_score': 'rephrase_clarity',
            'completeness_score': 'add_constraints',
            'answer_relevance': 'restructure',
            'good_similarity': 'add_examples',
            'fitness_score': 'modify_tone'
        }
        
        # Check if any improvement areas map to specific mutations
        for improvement in improvements:
            for metric, mutation in improvement_mapping.items():
                if metric in improvement.lower():
                    return mutation
        
        # Default mutations
        mutation_types = ["rephrase_clarity", "add_constraints", "modify_tone", "restructure", "add_examples"]
        return random.choice(mutation_types)
    
    def _extract_mutation_guidance(self, insights: Dict, mutation_type: str) -> str:
        """Extract specific guidance for mutation based on insights"""
        guidance = []
        
        optimal_chars = insights.get('optimal_characteristics', {})
        benchmarks = insights.get('performance_benchmarks', {})
        
        if mutation_type == 'rephrase_clarity':
            if 'clarity_score' in benchmarks:
                guidance.append(f"Target clarity score: {benchmarks['clarity_score']:.3f}")
            if 'prompt_length' in optimal_chars:
                guidance.append(f"Optimal prompt length: ~{optimal_chars['prompt_length']:.0f} words")
        
        elif mutation_type == 'add_constraints':
            if 'completeness_score' in benchmarks:
                guidance.append(f"Target completeness score: {benchmarks['completeness_score']:.3f}")
            guidance.append("Add specific constraints that improve task completion")
        
        elif mutation_type == 'restructure':
            if 'answer_relevance' in benchmarks:
                guidance.append(f"Target answer relevance: {benchmarks['answer_relevance']:.3f}")
            guidance.append("Reorganize for better logical flow and relevance")
        
        elif mutation_type == 'add_examples':
            guidance.append("Include examples that demonstrate high-performing patterns")
            if 'good_similarity' in benchmarks:
                guidance.append(f"Target similarity to ideal: {benchmarks['good_similarity']:.3f}")
        
        elif mutation_type == 'modify_tone':
            if 'fitness_score' in benchmarks:
                guidance.append(f"Target overall fitness: {benchmarks['fitness_score']:.3f}")
            guidance.append("Adjust tone and style for better performance")
        
        return '\n'.join(guidance) if guidance else "Apply general improvements based on analytics"
    
    def _mutate_prompt(self, prompt: str, mutation_type: Optional[str] = None) -> str:
        """Apply mutation operator using LLM"""
        mutation_types = [
            "rephrase_clarity",
            "add_constraints", 
            "modify_tone",
            "restructure",
            "add_examples"
        ]
        
        if not mutation_type:
            mutation_type = random.choice(mutation_types)
        
        mutation_prompt = f"""
        Apply a {mutation_type} mutation to this prompt to potentially improve its effectiveness.
        
        Original prompt: {prompt}
        
        Mutation instructions:
        - rephrase_clarity: Rewrite for better clarity and precision
        - add_constraints: Add specific constraints or requirements
        - modify_tone: Change the tone/style of instructions
        - restructure: Reorganize the prompt structure
        - add_examples: Include few-shot examples
        
        Return ONLY the mutated prompt, no explanation.
        """
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": mutation_prompt}]
        )
        
        return response.content[0].text.strip()
    
    def _crossover_prompts(self, prompt1: str, prompt2: str) -> str:
        """Combine two prompts using crossover"""
        crossover_prompt = f"""
        Combine the best elements of these two prompts into a single effective prompt:
        
        Prompt 1: {prompt1}
        Prompt 2: {prompt2}
        
        Create a hybrid that incorporates the strengths of both.
        Return ONLY the combined prompt.
        """
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": crossover_prompt}]
        )
        
        return response.content[0].text.strip()
    
    def _guided_generation(self, base_prompt: str, historical_best: List[Dict]) -> str:
        """Generate prompt guided by historical successes"""
        examples = "\n".join([f"- {p['prompt_text']} (score: {p['fitness_score']})" 
                             for p in historical_best])
        
        guided_prompt = f"""
        Generate an improved version of this prompt, inspired by these high-performing examples:
        
        Current prompt: {base_prompt}
        
        High-performing examples:
        {examples}
        
        Create a new prompt that learns from these successes.
        Return ONLY the new prompt.
        """
        
        response = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": guided_prompt}]
        )
        
        return response.content[0].text.strip()