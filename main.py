import asyncio
from datetime import datetime
import json
import logging
from typing import Dict, List, Any
import numpy as np
import os
import time
from dotenv import load_dotenv

from weaviate_manager import WeaviateManager
from generator import PromptGenerator
from executor import PromptExecutor
from evaluator import OpikEvaluator
from opik_analyzer import OpikAnalyzer
from dashboard_generator import EvolutionDashboard

load_dotenv()

POPULATION_SIZE = int(os.getenv("POPULATION_SIZE", 5))
GENERATIONS = int(os.getenv("GENERATIONS", 1))

class PromptEvolve:
    def __init__(self):
        self.weaviate = WeaviateManager()
        self.evaluator = OpikEvaluator()
        self.generator = PromptGenerator(self.weaviate, self.evaluator)  # Pass evaluator for Opik insights
        self.executor = PromptExecutor()
        self.analyzer = OpikAnalyzer(self.evaluator)  # Advanced pattern analysis
        self.setup_logging()
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('promptevolve.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    async def run_evolution(self, 
                          seed_prompt: str,
                          good_example: str,
                          bad_example: str,
                          generations: int = None) -> Dict:
        """Main evolutionary loop"""
        
        if generations is None:
            generations = GENERATIONS
            
        self.logger.info(f"Starting evolution with seed: {seed_prompt[:50]}...")
        
        # Initialize tracking
        evolution_history = {
            "generations": [],
            "best_prompt": None,
            "best_score": 0,
            "convergence_data": []
        }
        
        # Generate initial population
        population = self.generator.generate_initial_population(
            seed_prompt, 
            POPULATION_SIZE
        )
        
        for generation in range(generations):
            gen_start_time = time.time()
            self.logger.info(f"🔄 Generation {generation + 1}/{generations} - Processing {len(population)} prompts")
            
            # Set current generation in evaluator for tracking
            self.evaluator.set_current_generation(generation)
            
            # Execute all prompts with progress tracking
            exec_start = time.time()
            self.logger.info(f"📝 Executing {len(population)} prompts...")
            outputs = await self.executor.batch_execute(population)
            exec_time = time.time() - exec_start
            self.logger.info(f"✅ Prompt execution completed in {exec_time:.1f}s")
            
            # Evaluate outputs with enhanced Opik metrics
            eval_start = time.time()
            self.logger.info(f"🧪 Evaluating {len(outputs)} outputs with Opik metrics...")
            generation_data = []
            
            # Process evaluations with progress updates every 2 prompts
            for i, (prompt, output) in enumerate(zip(population, outputs)):
                if i % 2 == 0 or i == len(population) - 1:
                    self.logger.info(f"  📊 Evaluating prompt {i+1}/{len(population)}")
                
                fitness_score, eval_details = self.evaluator.evaluate_output(
                    output=output,
                    good_example=good_example,
                    bad_example=bad_example,
                    prompt_used=prompt
                )
                
                # Store in Weaviate with enhanced metadata
                prompt_data = {
                    "prompt_text": prompt,
                    "fitness_score": fitness_score,
                    "output": output,
                    "generation": generation,
                    "timestamp": datetime.now().replace(microsecond=0).isoformat() + "Z",
                    "target_model": self.executor.model,
                    "evaluation_details": json.dumps(eval_details)
                }
                
                self.weaviate.store_prompt_result(prompt_data)
                
                generation_data.append({
                    "prompt": prompt,
                    "fitness_score": fitness_score,
                    "output": output,
                    "eval_details": eval_details
                })
            
            # Track best performer
            best_in_gen = max(generation_data, key=lambda x: x['fitness_score'])
            if best_in_gen['fitness_score'] > evolution_history['best_score']:
                evolution_history['best_prompt'] = best_in_gen['prompt']
                evolution_history['best_score'] = best_in_gen['fitness_score']
            
            # Enhanced logging with Opik metrics breakdown
            scores = [d['fitness_score'] for d in generation_data]
            clarity_scores = [d['eval_details'].get('clarity_score', 0) for d in generation_data]
            relevance_scores = [d['eval_details'].get('answer_relevance', 0) for d in generation_data]
            
            gen_stats = {
                "generation": generation,
                "mean_fitness": np.mean(scores),
                "max_fitness": np.max(scores),
                "min_fitness": np.min(scores),
                "std_fitness": np.std(scores),
                "mean_clarity": np.mean(clarity_scores),
                "mean_relevance": np.mean(relevance_scores)
            }
            evolution_history['generations'].append(gen_stats)
            evolution_history['convergence_data'].append(np.mean(scores))
            
            eval_time = time.time() - eval_start
            gen_total_time = time.time() - gen_start_time
            
            self.logger.info(f"📈 Gen {generation+1} Results - Fitness: {gen_stats['mean_fitness']:.3f} "
                           f"(max: {gen_stats['max_fitness']:.3f}, min: {gen_stats['min_fitness']:.3f}) | "
                           f"Clarity: {gen_stats['mean_clarity']:.3f} | "
                           f"Relevance: {gen_stats['mean_relevance']:.3f}")
            self.logger.info(f"⏱️  Gen {generation+1} Timing - Total: {gen_total_time:.1f}s | "
                           f"Execution: {exec_time:.1f}s | Evaluation: {eval_time:.1f}s")
            
            # Show progress towards best score
            if evolution_history['best_score'] > 0:
                improvement = ((gen_stats['max_fitness'] - evolution_history['best_score']) / evolution_history['best_score']) * 100
                if improvement > 0:
                    self.logger.info(f"🚀 New best score! Improved by {improvement:.1f}%")
                else:
                    self.logger.info(f"📊 Current best remains: {evolution_history['best_score']:.3f}")
            
            # Opik-enhanced convergence and adaptation analysis
            if generation > 0 and generation % 3 == 0:  # Every 3 generations
                self.logger.info("Analyzing Opik patterns for adaptation...")
                patterns = self.analyzer.analyze_prompt_evolution_patterns(days_back=1)
                insights = self.analyzer.get_actionable_insights(patterns)
                
                # Log insights for monitoring
                if insights.get("immediate_actions"):
                    self.logger.info(f"Opik Insights - Immediate actions: {insights['immediate_actions']}")
                if insights.get("optimization_focus"):
                    self.logger.info(f"Opik Insights - Optimization focus: {insights['optimization_focus']}")
            
            # Enhanced convergence detection with Opik insights
            if self._check_convergence_with_opik_insights(evolution_history['convergence_data'], generation):
                self.logger.info("Convergence detected using Opik analytics, stopping early")
                break
            
            # Evolve to next generation using Opik-informed strategies
            if generation < generations - 1:
                self.logger.info(f"🧬 Evolving to generation {generation+2}...")
                population = self.generator.evolve_population(
                    generation_data,
                    generation
                )
                self.logger.info(f"✨ Generated {len(population)} new prompts for next generation")
        
        # Add final Opik analysis to results
        if evolution_history['generations']:
            final_patterns = self.analyzer.analyze_prompt_evolution_patterns(days_back=1)
            evolution_history['opik_insights'] = self.analyzer.get_actionable_insights(final_patterns)
            evolution_history['evolution_patterns'] = final_patterns
        
        # Clean up resources
        await self.executor.close()
        
        return evolution_history
    
    def _check_convergence(self, scores: List[float], window: int = 5) -> bool:
        """Check if evolution has converged"""
        if len(scores) < window:
            return False
        
        recent = scores[-window:]
        variance = np.var(recent)
        return variance < 0.001  # Threshold for convergence
    
    def _check_convergence_with_opik_insights(self, scores: List[float], generation: int) -> bool:
        """Enhanced convergence detection using Opik analytics"""
        # Standard convergence check
        if self._check_convergence(scores):
            return True
        
        # Only check Opik insights after enough generations
        if generation < 5:
            return False
        
        try:
            # Get insights for convergence detection
            insights = self.evaluator.get_insights_for_generation()
            benchmarks = insights.get('performance_benchmarks', {})
            
            # Check if we've reached performance benchmarks
            if benchmarks.get('fitness_score', 0) > 0:
                current_fitness = scores[-1] if scores else 0
                if current_fitness >= benchmarks['fitness_score'] * 0.95:  # 95% of benchmark
                    self.logger.info(f"Reached 95% of fitness benchmark: {current_fitness:.3f}")
                    return True
            
            # Check for plateau in multiple metrics (not just fitness)
            if len(scores) >= 5:
                recent_improvement = (scores[-1] - scores[-5]) / 5  # Improvement per generation
                if recent_improvement < 0.01:  # Very slow improvement
                    return True
                    
        except Exception as e:
            self.logger.warning(f"Error in Opik convergence check: {e}")
            
        return False

# Entry point
async def main():
    system = PromptEvolve()
    
    # Example usage
    # result = await system.run_evolution(
    #     seed_prompt="What is the distance between two cities?",
    #     good_example="The distance between New York and Los Angeles is approximately 2,789 miles (4,488 km) by road.",
    #     bad_example="far",
    #     generations=1
    # )

    # The complete 'seed_prompt' string, defining the tools and the user's query.
# This entire string is what your optimizer will work on improving.
    seed_prompt_string = """
    You have access to the following tools.

    tools = [
        {
            "type": "function",
            "function": {
                "name": "schedule_meeting",
                "description": "Schedules a new calendar event and sends invitations to the attendees.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "The title or subject of the calendar event."
                        },
                        "attendees": {
                            "type": "array",
                            "items": { "type": "string" },
                            "description": "A list of email addresses for the people to invite."
                        },
                        "time": {
                            "type": "string",
                            "description": "The date and time for the meeting, e.g., 'tomorrow at 10 AM'."
                        }
                    },
                    "required": ["title", "attendees", "time"]
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "send_email",
                "description": "Sends a new email message to one or more recipients.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string",
                            "description": "The subject line of the email."
                        },
                        "recipients": {
                            "type": "array",
                            "items": { "type": "string" },
                            "description": "A list of email addresses for the recipients."
                        },
                        "body": {
                            "type": "string",
                            "description": "The content or body of the email message."
                        }
                    },
                    "required": ["subject", "recipients", "body"]
                }
            }
        }
    ]

    user_query = "Hey, can you set something up with an email to the dev team about the Q3 launch strategy for tomorrow at 10 AM? The team members are clara@example.com and javier@example.com."
    """

    # The 'good_example' is the precise JSON output for the correct tool call.
    # The user wants to send an email, not schedule a meeting.
    good_example_output = """
    {
    "tool_name": "send_email",
    "arguments": {
        "subject": "Q3 launch strategy",
        "recipients": ["clara@example.com", "javier@example.com"],
        "body": "Hi team, I want to set something up to discuss the Q3 launch strategy tomorrow at 10 AM."
    }
    }
    """

    # The 'bad_example' shows the common mistake of calling the wrong tool.
    bad_example_output = """
    {
    "tool_name": "schedule_meeting",
    "arguments": {
        "title": "Q3 launch strategy",
        "attendees": ["clara@example.com", "javier@example.com"],
        "time": "tomorrow at 10 AM"
    }
    }
    """

# The final implementation using your system's method.
# Your PromptEvolve system will iterate on the 'seed_prompt_string' to more reliably produce the 'good_example_output'.
    # result = await system.run_evolution(
    #     seed_prompt=seed_prompt_string,
    #     good_example=good_example_output,
    #     bad_example=bad_example_output,
    #     generations=2  # Running for more generations will yield better results
    # )

    result = await system.run_evolution(
        seed_prompt='Get the key info from this meeting summary: "The Project Phoenix sync is on Fri at 3pm. John, Alice, and Bob attended. Key decisions were to delay the launch to Oct 1st and increase the budget by 15%. John is the project lead.',
        good_example='{"project_name": "Project Phoenix", "attendees": ["John", "Alice", "Bob"], "meeting_time": "Friday 3:00 PM", "key_decisions": ["Delay launch to October 1st", "Increase budget by 15%"], "project_lead": "John"}',
        bad_example="There was a Project Phoenix sync meeting on Friday at 3pm with John, Alice, and Bob where they decided to delay the launch and increase the budget, and John is the lead.",
        generations=2
    )
    
    print(f"\n{'='*60}")
    print("EVOLUTION COMPLETE - RESULTS")
    print(f"{'='*60}")
    print(f"Best Prompt: {result['best_prompt']}")
    print(f"Best Score: {result['best_score']:.3f}")
    print(f"Generations: {len(result['generations'])}")
    
    # Display Opik insights if available
    if 'opik_insights' in result:
        print(f"\n{'='*40}")
        print("OPIK ANALYTICS INSIGHTS")
        print(f"{'='*40}")
        insights = result['opik_insights']
        
        if insights.get('immediate_actions'):
            print("Immediate Actions:")
            for action in insights['immediate_actions']:
                print(f"  • {action}")
        
        if insights.get('optimization_focus'):
            print("\nOptimization Focus:")
            for focus in insights['optimization_focus']:
                print(f"  • {focus}")
                
        if insights.get('strategic_improvements'):
            print("\nStrategic Improvements:")
            for improvement in insights['strategic_improvements']:
                print(f"  • {improvement}")
    
    print(f"{'='*60}")
    
    # Generate interactive dashboard
    print("\n📊 Generating interactive dashboard...")
    dashboard = EvolutionDashboard()
    dashboard_path = dashboard.generate_dashboard(result)
    print(f"🎯 Dashboard saved to: {dashboard_path}")
    print("💡 Open the HTML file in your browser to view the interactive dashboard!")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        # Ensure all resources are properly closed
        import gc
        gc.collect()