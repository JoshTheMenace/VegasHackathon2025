import json
from datetime import datetime
from typing import Dict, List, Any
import os

class EvolutionDashboard:
    """Generate interactive HTML dashboard for prompt evolution results"""
    
    def __init__(self):
        self.template = self._load_template()
    
    def generate_dashboard(self, evolution_results: Dict[str, Any], output_path: str = "evolution_dashboard.html"):
        """Generate interactive HTML dashboard from evolution results"""
        
        # Extract data for visualization
        generations_data = evolution_results.get('generations', [])
        convergence_data = evolution_results.get('convergence_data', [])
        opik_insights = evolution_results.get('opik_insights', {})
        evolution_patterns = evolution_results.get('evolution_patterns', {})
        
        # Prepare data for charts
        chart_data = self._prepare_chart_data(generations_data, convergence_data)
        
        # Generate HTML content
        html_content = self.template.format(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            best_prompt=evolution_results.get('best_prompt', 'N/A'),
            best_score=evolution_results.get('best_score', 0),
            total_generations=len(generations_data),
            chart_data=json.dumps(chart_data),
            summary_stats=self._generate_summary_stats(evolution_results),
            opik_insights_html=self._generate_opik_insights_html(opik_insights),
            evolution_patterns_html=self._generate_evolution_patterns_html(evolution_patterns),
            generation_details=self._generate_generation_details(generations_data)
        )
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"📊 Dashboard generated: {output_path}")
        return output_path
    
    def _prepare_chart_data(self, generations_data: List[Dict], convergence_data: List[float]) -> Dict:
        """Prepare data for JavaScript charts"""
        
        chart_data = {
            "fitness_evolution": {
                "labels": [f"Gen {i+1}" for i in range(len(generations_data))],
                "datasets": [
                    {
                        "label": "Mean Fitness",
                        "data": [gen.get('mean_fitness', 0) for gen in generations_data],
                        "borderColor": "rgb(75, 192, 192)",
                        "backgroundColor": "rgba(75, 192, 192, 0.2)"
                    },
                    {
                        "label": "Max Fitness", 
                        "data": [gen.get('max_fitness', 0) for gen in generations_data],
                        "borderColor": "rgb(255, 99, 132)",
                        "backgroundColor": "rgba(255, 99, 132, 0.2)"
                    }
                ]
            },
            "metrics_breakdown": {
                "labels": [f"Gen {i+1}" for i in range(len(generations_data))],
                "datasets": [
                    {
                        "label": "Clarity Score",
                        "data": [gen.get('mean_clarity', 0) for gen in generations_data],
                        "borderColor": "rgb(54, 162, 235)",
                        "backgroundColor": "rgba(54, 162, 235, 0.2)"
                    },
                    {
                        "label": "Relevance Score",
                        "data": [gen.get('mean_relevance', 0) for gen in generations_data],
                        "borderColor": "rgb(255, 206, 86)",
                        "backgroundColor": "rgba(255, 206, 86, 0.2)"
                    }
                ]
            },
            "convergence": {
                "labels": [f"Gen {i+1}" for i in range(len(convergence_data))],
                "data": convergence_data
            }
        }
        
        return chart_data
    
    def _generate_summary_stats(self, evolution_results: Dict) -> str:
        """Generate summary statistics HTML"""
        generations = evolution_results.get('generations', [])
        
        if not generations:
            return "<p>No generation data available</p>"
        
        final_gen = generations[-1]
        initial_gen = generations[0]
        
        improvement = ((final_gen.get('mean_fitness', 0) - initial_gen.get('mean_fitness', 0)) / 
                      initial_gen.get('mean_fitness', 1)) * 100
        
        html = f"""
        <div class="row">
            <div class="col-md-3">
                <div class="stat-card">
                    <h3>{evolution_results.get('best_score', 0):.3f}</h3>
                    <p>Best Score Achieved</p>
                </div>
            </div>
            <div class="col-md-3">
                <div class="stat-card">
                    <h3>{improvement:+.1f}%</h3>
                    <p>Total Improvement</p>
                </div>
            </div>
            <div class="col-md-3">
                <div class="stat-card">
                    <h3>{len(generations)}</h3>
                    <p>Generations Completed</p>
                </div>
            </div>
            <div class="col-md-3">
                <div class="stat-card">
                    <h3>{final_gen.get('mean_clarity', 0):.3f}</h3>
                    <p>Final Clarity Score</p>
                </div>
            </div>
        </div>
        """
        
        return html
    
    def _generate_opik_insights_html(self, opik_insights: Dict) -> str:
        """Generate Opik insights HTML section"""
        if not opik_insights:
            return "<p>No Opik insights available</p>"
        
        html = "<div class='insights-section'>"
        
        if opik_insights.get('immediate_actions'):
            html += "<h4>🎯 Immediate Actions</h4><ul>"
            for action in opik_insights['immediate_actions']:
                html += f"<li>{action}</li>"
            html += "</ul>"
        
        if opik_insights.get('optimization_focus'):
            html += "<h4>🔍 Optimization Focus</h4><ul>"
            for focus in opik_insights['optimization_focus']:
                html += f"<li>{focus}</li>"
            html += "</ul>"
        
        if opik_insights.get('strategic_improvements'):
            html += "<h4>📈 Strategic Improvements</h4><ul>"
            for improvement in opik_insights['strategic_improvements']:
                html += f"<li>{improvement}</li>"
            html += "</ul>"
        
        if opik_insights.get('avoid_patterns'):
            html += "<h4>⚠️ Patterns to Avoid</h4><ul>"
            for pattern in opik_insights['avoid_patterns']:
                html += f"<li>{pattern}</li>"
            html += "</ul>"
        
        html += "</div>"
        return html
    
    def _generate_evolution_patterns_html(self, evolution_patterns: Dict) -> str:
        """Generate evolution patterns HTML section"""
        if not evolution_patterns:
            return "<p>No evolution patterns available</p>"
        
        html = "<div class='patterns-section'>"
        
        # Success patterns
        success_patterns = evolution_patterns.get('success_patterns', {})
        if success_patterns:
            html += "<h4>✅ Success Patterns</h4>"
            
            common_phrases = success_patterns.get('common_phrases', [])
            if common_phrases:
                html += "<h5>Common Successful Phrases:</h5><ul>"
                for phrase, count in common_phrases[:5]:
                    html += f"<li><code>{phrase}</code> (used {count} times)</li>"
                html += "</ul>"
            
            structural = success_patterns.get('structural_patterns', {})
            if structural:
                html += f"<h5>Structural Patterns:</h5>"
                html += f"<p>Average sentences: {structural.get('avg_sentences', 0):.1f}</p>"
                html += f"<p>Example usage: {structural.get('example_usage', 0):.1%}</p>"
        
        # Linguistic patterns
        linguistic = evolution_patterns.get('linguistic_patterns', {})
        if linguistic:
            html += "<h4>📝 Linguistic Analysis</h4>"
            vocab = linguistic.get('vocabulary_complexity', {})
            if vocab:
                html += f"<p>Vocabulary diversity: {vocab.get('vocabulary_diversity', 0):.3f}</p>"
                html += f"<p>Average word length: {vocab.get('avg_word_length', 0):.1f}</p>"
        
        html += "</div>"
        return html
    
    def _generate_generation_details(self, generations_data: List[Dict]) -> str:
        """Generate detailed generation breakdown"""
        if not generations_data:
            return "<p>No generation data available</p>"
        
        html = "<div class='table-responsive'><table class='table table-striped'>"
        html += """
        <thead>
            <tr>
                <th>Generation</th>
                <th>Mean Fitness</th>
                <th>Max Fitness</th>
                <th>Min Fitness</th>
                <th>Clarity</th>
                <th>Relevance</th>
                <th>Std Dev</th>
            </tr>
        </thead>
        <tbody>
        """
        
        for gen_data in generations_data:
            html += f"""
            <tr>
                <td>{gen_data.get('generation', 0) + 1}</td>
                <td>{gen_data.get('mean_fitness', 0):.3f}</td>
                <td>{gen_data.get('max_fitness', 0):.3f}</td>
                <td>{gen_data.get('min_fitness', 0):.3f}</td>
                <td>{gen_data.get('mean_clarity', 0):.3f}</td>
                <td>{gen_data.get('mean_relevance', 0):.3f}</td>
                <td>{gen_data.get('std_fitness', 0):.3f}</td>
            </tr>
            """
        
        html += "</tbody></table></div>"
        return html
    
    def _load_template(self) -> str:
        """Load the HTML template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PromptEvolve Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }}
        .dashboard-container {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            margin: 20px;
            padding: 30px;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
            color: #333;
        }}
        .header h1 {{
            background: linear-gradient(45deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: bold;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            margin-bottom: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        }}
        .stat-card h3 {{
            font-size: 2.5rem;
            margin-bottom: 5px;
            font-weight: bold;
        }}
        .chart-container {{
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .insights-section, .patterns-section {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            border-left: 5px solid #6c5ce7;
        }}
        .best-prompt {{
            background: #e8f5e8;
            border: 2px solid #28a745;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 30px;
        }}
        .best-prompt h4 {{
            color: #155724;
        }}
        .best-prompt pre {{
            background: white;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 15px;
            white-space: pre-wrap;
            word-wrap: break-word;
            max-height: 300px;
            overflow-y: auto;
        }}
        .nav-tabs .nav-link.active {{
            background: #6c5ce7;
            color: white;
            border-color: #6c5ce7;
        }}
        .timestamp {{
            color: #666;
            font-size: 0.9rem;
            text-align: center;
            margin-bottom: 20px;
        }}
    </style>
</head>
<body>
    <div class="dashboard-container">
        <div class="header">
            <h1>🧬 PromptEvolve Dashboard</h1>
            <div class="timestamp">Generated on {timestamp}</div>
        </div>
        
        <!-- Summary Statistics -->
        <div class="section">
            <h2>📊 Summary Statistics</h2>
            {summary_stats}
        </div>
        
        <!-- Best Prompt Section -->
        <div class="best-prompt">
            <h4>🏆 Best Performing Prompt (Score: {best_score:.3f})</h4>
            <pre>{best_prompt}</pre>
        </div>
        
        <!-- Charts Section -->
        <div class="row">
            <div class="col-lg-6">
                <div class="chart-container">
                    <h4>📈 Fitness Evolution</h4>
                    <canvas id="fitnessChart"></canvas>
                </div>
            </div>
            <div class="col-lg-6">
                <div class="chart-container">
                    <h4>🎯 Metrics Breakdown</h4>
                    <canvas id="metricsChart"></canvas>
                </div>
            </div>
        </div>
        
        <!-- Tabs Section -->
        <ul class="nav nav-tabs" id="dashboardTabs" role="tablist">
            <li class="nav-item" role="presentation">
                <button class="nav-link active" id="insights-tab" data-bs-toggle="tab" data-bs-target="#insights" type="button" role="tab">🎯 Opik Insights</button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link" id="patterns-tab" data-bs-toggle="tab" data-bs-target="#patterns" type="button" role="tab">🔍 Evolution Patterns</button>
            </li>
            <li class="nav-item" role="presentation">
                <button class="nav-link" id="details-tab" data-bs-toggle="tab" data-bs-target="#details" type="button" role="tab">📋 Generation Details</button>
            </li>
        </ul>
        
        <div class="tab-content" id="dashboardTabsContent">
            <div class="tab-pane fade show active" id="insights" role="tabpanel">
                <div class="mt-3">
                    <h3>🎯 Opik Analytics Insights</h3>
                    {opik_insights_html}
                </div>
            </div>
            <div class="tab-pane fade" id="patterns" role="tabpanel">
                <div class="mt-3">
                    <h3>🔍 Evolution Patterns</h3>
                    {evolution_patterns_html}
                </div>
            </div>
            <div class="tab-pane fade" id="details" role="tabpanel">
                <div class="mt-3">
                    <h3>📋 Generation by Generation Details</h3>
                    {generation_details}
                </div>
            </div>
        </div>
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // Chart configuration
        const chartData = {chart_data};
        
        // Fitness Evolution Chart
        const fitnessCtx = document.getElementById('fitnessChart').getContext('2d');
        new Chart(fitnessCtx, {{
            type: 'line',
            data: chartData.fitness_evolution,
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'top',
                    }},
                    title: {{
                        display: true,
                        text: 'Fitness Score Evolution Across Generations'
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 1.0
                    }}
                }}
            }}
        }});
        
        // Metrics Breakdown Chart
        const metricsCtx = document.getElementById('metricsChart').getContext('2d');
        new Chart(metricsCtx, {{
            type: 'line',
            data: chartData.metrics_breakdown,
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'top',
                    }},
                    title: {{
                        display: true,
                        text: 'Metrics Breakdown by Generation'
                    }}
                }},
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 1.0
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
        """