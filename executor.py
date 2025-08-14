import openai
from typing import List, Dict
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential
import os
from dotenv import load_dotenv
import logging

load_dotenv()

class PromptExecutor:
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.model = os.getenv("EXECUTOR_MODEL")
        self.logger = logging.getLogger(__name__)
    
    async def close(self):
        """Close the HTTP client properly"""
        if hasattr(self.client, 'close'):
            await self.client.close()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def execute_prompt(self, prompt: str) -> str:
        """Execute a single prompt and return output"""
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"Execution error: {e}")
            return ""
    
    async def batch_execute(self, prompts: List[str], max_concurrent: int = 3) -> List[str]:
        """Execute multiple prompts with controlled concurrency"""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def execute_with_semaphore(prompt: str, index: int) -> str:
            async with semaphore:
                self.logger.info(f"    🔄 Executing prompt {index+1}/{len(prompts)}")
                result = await self.execute_prompt(prompt)
                self.logger.info(f"    ✅ Completed prompt {index+1}/{len(prompts)}")
                return result
        
        tasks = [execute_with_semaphore(prompt, i) for i, prompt in enumerate(prompts)]
        results = await asyncio.gather(*tasks)
        return results