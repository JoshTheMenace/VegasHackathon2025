import logging
from typing import Dict, Any
import time
import json
import asyncio
from functools import wraps

class RobustExecutor:
    def __init__(self):
        self.fallback_responses = {}
        self.error_threshold = 3
        self.logger = logging.getLogger(__name__)
    
    async def execute_with_fallback(self, prompt: str, execute_func) -> str:
        try:
            return await execute_func(prompt)
        except Exception as e:
            # Log error
            self.logger.error(f"Execution failed: {e}")
            
            # Use cached response if available
            if prompt in self.fallback_responses:
                return self.fallback_responses[prompt]
            
            # Return empty string as last resort
            return ""
    
    def cache_response(self, prompt: str, response: str):
        """Cache a successful response for fallback"""
        self.fallback_responses[prompt] = response

class CostTracker:
    def __init__(self):
        self.token_costs = {
            'gpt-4o-mini': 0.00015,  # per 1k tokens
            'claude-3-sonnet': 0.003,
            'text-embedding-3-small': 0.00002,
            'gpt-4-turbo': 0.01
        }
        self.total_cost = 0
        self.usage_log = []
    
    def track_usage(self, model: str, tokens: int, operation: str = "unknown"):
        cost = (tokens / 1000) * self.token_costs.get(model, 0)
        self.total_cost += cost
        
        usage_entry = {
            'timestamp': time.time(),
            'model': model,
            'tokens': tokens,
            'cost': cost,
            'operation': operation
        }
        self.usage_log.append(usage_entry)
        
        return cost
    
    def get_total_cost(self) -> float:
        return self.total_cost
    
    def get_cost_breakdown(self) -> Dict[str, float]:
        breakdown = {}
        for entry in self.usage_log:
            model = entry['model']
            breakdown[model] = breakdown.get(model, 0) + entry['cost']
        return breakdown
    
    def save_usage_report(self, filename: str = "cost_report.json"):
        report = {
            'total_cost': self.total_cost,
            'cost_breakdown': self.get_cost_breakdown(),
            'detailed_usage': self.usage_log
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2)

def rate_limit(calls_per_second: int = 1):
    """Decorator to rate limit function calls"""
    min_interval = 1.0 / calls_per_second
    last_called = [0.0]
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed
            if left_to_wait > 0:
                await asyncio.sleep(left_to_wait)
            ret = await func(*args, **kwargs)
            last_called[0] = time.time()
            return ret
        return wrapper
    return decorator

class PerformanceMonitor:
    def __init__(self):
        self.metrics = {
            'execution_times': [],
            'error_counts': {},
            'api_calls': 0,
            'successful_calls': 0
        }
    
    def record_execution_time(self, operation: str, duration: float):
        self.metrics['execution_times'].append({
            'operation': operation,
            'duration': duration,
            'timestamp': time.time()
        })
    
    def record_error(self, error_type: str):
        self.metrics['error_counts'][error_type] = \
            self.metrics['error_counts'].get(error_type, 0) + 1
    
    def record_api_call(self, successful: bool = True):
        self.metrics['api_calls'] += 1
        if successful:
            self.metrics['successful_calls'] += 1
    
    def get_success_rate(self) -> float:
        if self.metrics['api_calls'] == 0:
            return 0.0
        return self.metrics['successful_calls'] / self.metrics['api_calls']
    
    def get_average_execution_time(self, operation: str = None) -> float:
        times = self.metrics['execution_times']
        if operation:
            times = [t for t in times if t['operation'] == operation]
        
        if not times:
            return 0.0
        
        return sum(t['duration'] for t in times) / len(times)

def performance_timer(operation_name: str = "unknown"):
    """Decorator to time function execution"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start_time
                print(f"{operation_name} took {duration:.2f} seconds")
        return wrapper
    return decorator

class ConfigValidator:
    @staticmethod
    def validate_env_vars():
        """Validate that all required environment variables are set"""
        required_vars = [
            'OPENAI_API_KEY',
            'ANTHROPIC_API_KEY',
            'WEAVIATE_URL',
            'WEAVIATE_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            import os
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
    
    @staticmethod
    def validate_model_config():
        """Validate model configuration"""
        import os
        
        generator_model = os.getenv("GENERATOR_MODEL")
        executor_model = os.getenv("EXECUTOR_MODEL")
        evaluator_model = os.getenv("EVALUATOR_MODEL")
        
        valid_models = {
            'claude-3-sonnet-20240229',
            'gpt-4o-mini',
            'gpt-4-turbo',
            'gpt-3.5-turbo'
        }
        
        for model_name, model_value in [
            ("GENERATOR_MODEL", generator_model),
            ("EXECUTOR_MODEL", executor_model),
            ("EVALUATOR_MODEL", evaluator_model)
        ]:
            if model_value not in valid_models:
                print(f"Warning: {model_name} value '{model_value}' may not be valid")
        
        return True

class Logger:
    @staticmethod
    def setup_logger(name: str, log_file: str = None, level: int = logging.INFO):
        """Set up a logger with both file and console handlers"""
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # Clear existing handlers
        logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler (if specified)
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger