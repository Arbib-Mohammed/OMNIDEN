from src.helpers.config import settings
from src.models.enums.provider_enums import SearchProviderType, ScraperProviderType, LLMProviderType
from src.providers.interfaces.search_interface import ISearchProvider
from src.providers.interfaces.scraper_interface import IScraperProvider
from src.providers.interfaces.llm_interface import ILLMProvider
from src.providers.search.exa_provider import ExaProvider
from src.providers.scraper.firecrawl_provider import FirecrawlProvider
from src.providers.llm.gemini_provider import GeminiProvider

class ProviderFactory:
    """Factory to instantiate external service providers based on configuration or enums."""
    
    @staticmethod
    def get_search_provider(provider_type: SearchProviderType = SearchProviderType.EXA) -> ISearchProvider:
        if provider_type == SearchProviderType.EXA:
            return ExaProvider(
                api_key=settings.EXA_API_KEY,
                include_domains=settings.EXA_INCLUDE_DOMAINS,
            )
        raise ValueError(f"Unsupported search provider: {provider_type}")
        
    @staticmethod
    def get_scraper_provider(provider_type: ScraperProviderType = ScraperProviderType.FIRECRAWL) -> IScraperProvider:
        if provider_type == ScraperProviderType.FIRECRAWL:
            return FirecrawlProvider(api_key=settings.FIRECRAWL_API_KEY)
        raise ValueError(f"Unsupported scraper provider: {provider_type}")
        
    @staticmethod
    def get_llm_provider(provider_type: LLMProviderType = LLMProviderType.GEMINI) -> ILLMProvider:
        if provider_type == LLMProviderType.GEMINI:
            return GeminiProvider(api_key=settings.GEMINI_API_KEY, model_name=settings.GEMINI_MODEL)
        raise ValueError(f"Unsupported LLM provider: {provider_type}")
