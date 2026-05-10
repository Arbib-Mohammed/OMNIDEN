from abc import ABC, abstractmethod
from typing import List

class ISearchProvider(ABC):
    """Interface for search engines (e.g. Exa, Google)"""
    
    @abstractmethod
    async def search(self, query: str, country: str, limit: int) -> List[str]:
        """
        Searches the web and returns a list of URLs pointing to merchant product pages.
        """
        pass
