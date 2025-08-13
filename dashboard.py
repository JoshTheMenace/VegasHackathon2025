import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from typing import Dict, List
import pandas as pd

class EvolutionDashboard:
    def __init__(self, evolution_history: Dict):
        self.history = evolution_history
    
    def create_convergence_plot(self):
        """Visualize fitness score convergence"""
        fig = go.Figure()
        
        generations = [g['generation'] for g in self.history['generations']]
        mean_fitness = [g['mean_fitness'] for g in self.history['generations']]
        max_fitness = [g['max_fitness'] for g in self.history['generations']]
        min_fitness = [g['min_fitness'] for g in self.history['generations']]
        
        fig.add_trace(go.Scatter(
            x=generations, y=mean_fitness,
            mode='lines+markers',
            name='Mean Fitness',
            line=dict(color='blue')
        ))
        
        fig.add_trace(go.Scatter(
            x=generations, y=max_fitness,
            mode='lines+markers',
            name='Max Fitness',
            line=dict(color='green')
        ))
        
        fig.add_trace(go.Scatter(
            x=generations, y=min_fitness,
            mode='lines+markers',
            name='Min Fitness',
            line=dict(color='red')
        ))
        
        fig.update_layout(
            title='Fitness Score Evolution Over Generations',
            xaxis_title='Generation',
            yaxis_title='Fitness Score',
            hovermode='x unified'
        )
        
        return fig
    
    def create_diversity_plot(self):
        """Visualize population diversity over time"""
        if 'diversity_scores' not in self.history:
            return None
        
        fig = go.Figure()
        
        generations = list(range(len(self.history['diversity_scores'])))
        diversity_scores = self.history['diversity_scores']
        
        fig.add_trace(go.Scatter(
            x=generations,
            y=diversity_scores,
            mode='lines+markers',
            name='Population Diversity',
            line=dict(color='purple')
        ))
        
        fig.update_layout(
            title='Population Diversity Over Generations',
            xaxis_title='Generation',
            yaxis_title='Diversity Score',
            yaxis=dict(range=[0, 1])
        )
        
        return fig
    
    def create_fitness_distribution_heatmap(self):
        """Create a heatmap showing fitness distribution across generations"""
        if not self.history['generations']:
            return None
        
        # Create data for heatmap
        generations = []
        fitness_values = []
        
        for gen_data in self.history['generations']:
            gen_num = gen_data['generation']
            # Create bins for fitness scores
            for i in range(10):  # 10 bins from 0 to 1
                bin_start = i * 0.1
                bin_end = (i + 1) * 0.1
                # Count how many prompts fall in this fitness range
                count = 1 if bin_start <= gen_data['mean_fitness'] < bin_end else 0
                generations.append(gen_num)
                fitness_values.append(count)
        
        fig = go.Figure(data=go.Heatmap(
            z=fitness_values,
            x=generations,
            y=['0.0-0.1', '0.1-0.2', '0.2-0.3', '0.3-0.4', '0.4-0.5',
               '0.5-0.6', '0.6-0.7', '0.7-0.8', '0.8-0.9', '0.9-1.0'],
            colorscale='Viridis'
        ))
        
        fig.update_layout(
            title='Fitness Distribution Heatmap',
            xaxis_title='Generation',
            yaxis_title='Fitness Score Range'
        )
        
        return fig
    
    def create_summary_stats_table(self):
        """Create a summary statistics table"""
        if not self.history['generations']:
            return None
        
        last_gen = self.history['generations'][-1]
        
        stats_data = {
            'Metric': [
                'Best Overall Score',
                'Final Generation Mean',
                'Final Generation Max',
                'Final Generation Min',
                'Total Generations',
                'Convergence Detected'
            ],
            'Value': [
                f"{self.history['best_score']:.4f}",
                f"{last_gen['mean_fitness']:.4f}",
                f"{last_gen['max_fitness']:.4f}",
                f"{last_gen['min_fitness']:.4f}",
                len(self.history['generations']),
                'Yes' if len(self.history['convergence_data']) > 5 else 'No'
            ]
        }
        
        df = pd.DataFrame(stats_data)
        
        fig = go.Figure(data=[go.Table(
            header=dict(values=list(df.columns),
                       fill_color='paleturquoise',
                       align='left'),
            cells=dict(values=[df[col] for col in df.columns],
                      fill_color='lavender',
                      align='left'))
        ])
        
        fig.update_layout(title='Evolution Summary Statistics')
        
        return fig
    
    def create_full_dashboard(self):
        """Create a comprehensive dashboard with all visualizations"""
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Fitness Evolution', 'Population Diversity', 
                          'Fitness Distribution', 'Summary Statistics'),
            specs=[[{"type": "scatter"}, {"type": "scatter"}],
                   [{"type": "heatmap"}, {"type": "table"}]]
        )
        
        # Add convergence plot
        generations = [g['generation'] for g in self.history['generations']]
        mean_fitness = [g['mean_fitness'] for g in self.history['generations']]
        max_fitness = [g['max_fitness'] for g in self.history['generations']]
        
        fig.add_trace(
            go.Scatter(x=generations, y=mean_fitness, name='Mean Fitness',
                      mode='lines+markers', line=dict(color='blue')),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(x=generations, y=max_fitness, name='Max Fitness',
                      mode='lines+markers', line=dict(color='green')),
            row=1, col=1
        )
        
        # Add diversity plot if available
        if 'diversity_scores' in self.history:
            diversity_gens = list(range(len(self.history['diversity_scores'])))
            fig.add_trace(
                go.Scatter(x=diversity_gens, y=self.history['diversity_scores'],
                          name='Diversity', mode='lines+markers',
                          line=dict(color='purple')),
                row=1, col=2
            )
        
        # Update layout
        fig.update_layout(
            height=800,
            title_text="PromptEvolve Dashboard",
            showlegend=True
        )
        
        return fig
    
    def save_dashboard(self, filename: str = "evolution_dashboard.html"):
        """Save the dashboard as an HTML file"""
        dashboard = self.create_full_dashboard()
        dashboard.write_html(filename)
        print(f"Dashboard saved as {filename}")
    
    def display_best_prompt_info(self):
        """Display information about the best prompt found"""
        print("\n" + "="*50)
        print("BEST PROMPT FOUND")
        print("="*50)
        print(f"Score: {self.history['best_score']:.4f}")
        print(f"Prompt: {self.history['best_prompt']}")
        print("="*50)