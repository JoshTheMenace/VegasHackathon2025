import weaviate
from weaviate.classes.config import Configure, Property, DataType
from weaviate.classes.query import Filter, Sort
from weaviate.auth import AuthApiKey
import os
from typing import List, Dict, Any
import json
from dotenv import load_dotenv

load_dotenv()

class WeaviateManager:
    def __init__(self):
        self.client = weaviate.connect_to_weaviate_cloud(
            cluster_url=os.getenv("WEAVIATE_URL"),
            auth_credentials=AuthApiKey(os.getenv("WEAVIATE_API_KEY")),
            headers={
                "X-OpenAI-Api-Key": os.getenv("OPENAI_API_KEY")
            }
        )
        self.setup_schema()
    
    def setup_schema(self):
        """Create PromptMemory collection with proper schema"""
        if self.client.collections.exists("PromptMemory"):
            self.client.collections.delete("PromptMemory")
        
        self.client.collections.create(
            name="PromptMemory",
            vectorizer_config=Configure.Vectorizer.text2vec_openai(
                model="text-embedding-3-small"
            ),
            properties=[
                Property(name="prompt_text", data_type=DataType.TEXT),
                Property(name="fitness_score", data_type=DataType.NUMBER),
                Property(name="output", data_type=DataType.TEXT),
                Property(name="generation", data_type=DataType.INT),
                Property(name="parent_ids", data_type=DataType.TEXT_ARRAY),
                Property(name="mutation_type", data_type=DataType.TEXT),
                Property(name="timestamp", data_type=DataType.DATE),
                Property(name="target_model", data_type=DataType.TEXT),
                Property(name="evaluation_details", data_type=DataType.TEXT)
            ]
        )
        
    def __del__(self):
        """Close the connection when the object is destroyed"""
        if hasattr(self, 'client'):
            self.client.close()
    
    def store_prompt_result(self, prompt_data: Dict[str, Any]) -> str:
        """Store a prompt and its evaluation results"""
        collection = self.client.collections.get("PromptMemory")
        result = collection.data.insert(prompt_data)
        return str(result)
    
    def get_top_prompts(self, k: int = 5, min_score: float = 0.5) -> List[Dict]:
        """Retrieve top-performing prompts for inspiration"""
        collection = self.client.collections.get("PromptMemory")
        try:
            results = collection.query.fetch_objects(
                where=Filter.by_property("fitness_score").greater_than(min_score),
                sort=Sort.by_property("fitness_score", ascending=False),
                limit=k
            )
            return [obj.properties for obj in results.objects]
        except Exception as e:
            # Fallback: get all and filter in Python if Weaviate query fails
            results = collection.query.fetch_objects(limit=k * 2)  # Get more to filter
            filtered = [obj.properties for obj in results.objects 
                       if obj.properties.get("fitness_score", 0) > min_score]
            # Sort by fitness_score descending
            filtered.sort(key=lambda x: x.get("fitness_score", 0), reverse=True)
            return filtered[:k]
    
    def semantic_search(self, query: str, k: int = 5) -> List[Dict]:
        """Find similar prompts using vector search"""
        collection = self.client.collections.get("PromptMemory")
        results = collection.query.near_text(
            query=query,
            limit=k,
            return_properties=["prompt_text", "fitness_score", "output"]
        )
        return [obj.properties for obj in results.objects]