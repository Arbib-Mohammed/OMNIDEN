from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    # API Keys
    EXA_API_KEY: str
    FIRECRAWL_API_KEY: str
    GEMINI_API_KEY: str

    # Pipeline Settings
    GEMINI_MODEL: str = "gemini-2.5-flash"
    MAX_SCRAPE_CHARS: int = 8000
    MAX_SEARCH_RESULTS: int = 5

    # Exa Search — Whitelist of known e-commerce stores
    # Using includeDomains guarantees Exa only returns actual stores, not blogs/comparators.
    # Add stores per country as needed (FR, US, MA, etc.)
    EXA_INCLUDE_DOMAINS: List[str] = [
        # France
        "amazon.fr",
        "fnac.com",
        "cdiscount.com",
        "darty.com",
        "boulanger.com",
        "samsung.com",
        "apple.com",
        "micromania.fr",
        "ldlc.com",
        "materiel.net",
        "rakuten.com",
        "backmarket.fr",
        "rueducommerce.fr",
        # International
        "amazon.com",
        "amazon.de",
        "amazon.es",
        "ebay.com",
        "ebay.fr",
        "bestbuy.com",
        "walmart.com",
        "newegg.com",
        # Morocco
        "jumia.ma",
        "marjane.com",
        "electroplanet.ma",
        "virgin.ma",
        "hmizat.ma",
    ]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

# Global settings instance
settings = Settings()
