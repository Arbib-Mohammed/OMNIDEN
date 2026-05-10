from abc import ABC, abstractmethod
from typing import List
from pydantic import BaseModel

class ILLMProvider(ABC):
    """Interface for LLM extraction (e.g. Gemini, OpenAI)"""
    
    @abstractmethod
    async def extract_products(self, prompt: str, schema_class: type[BaseModel]) -> List[BaseModel]:
        """
        Analyzes prompt containing scraped markdown and returns a list of Pydantic models.
        """
        pass
