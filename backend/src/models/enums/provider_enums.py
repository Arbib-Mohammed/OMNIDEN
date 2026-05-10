from enum import Enum

class SearchProviderType(str, Enum):
    EXA = "EXA"
    GOOGLE = "GOOGLE"

class ScraperProviderType(str, Enum):
    FIRECRAWL = "FIRECRAWL"
    PLAYWRIGHT = "PLAYWRIGHT"

class LLMProviderType(str, Enum):
    GEMINI = "GEMINI"
    OPENAI = "OPENAI"

class SearchStatus(str, Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
