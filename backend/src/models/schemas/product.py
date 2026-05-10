import hashlib
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any
from datetime import datetime
from src.models.enums.product_enums import ProductCategory, Currency, ProductCondition


class ReviewSummary(BaseModel):
    """Data for the Ranking Agent to assess 'Social Proof'"""
    average_rating: float = Field(0.0, ge=0, le=5)
    review_count: int = Field(0, ge=0)
    top_positive_snippet: Optional[str] = None
    top_negative_snippet: Optional[str] = None
    has_verified_purchases: bool = False


class ShippingInfo(BaseModel):
    """Data for calculating 'Total Cost' and 'Urgency'"""
    cost: float = Field(0.0, ge=0)
    currency: Currency = Field(Currency.EUR, description="The currency extracted from the page")
    estimated_delivery_days: Optional[int] = None
    is_free_shipping: bool = False
    ships_to_morocco: bool = True


class Product(BaseModel):
    """
    The Core Omniden Product Model.
    Designed for multi-agent processing (Harvester -> Ranker).
    """
    # 1. Identity & Tracking (Rule 6: Idempotency)
    id: str = Field(..., description="SHA-256 hash of the source_url")
    source_name: str = Field(..., description="e.g., Amazon, Jumia, Avito")
    source_url: HttpUrl

    model_number: Optional[str] = None

    # 2. Commercial Data
    title: str = Field(..., min_length=2)
    price: float = Field(..., gt=0)
    currency: Currency = Field(..., description="The currency extracted from the page")
    condition: ProductCondition = ProductCondition.NEW
    is_available: bool = True

    # 3. Deep Metadata (For the Ranking Agent)
    category: ProductCategory = ProductCategory.OTHER
    specifications: Dict[str, Any] = Field(
        default_factory=dict,
        description="Technical specs like 'RAM', 'Storage', 'Color'"
    )
    reviews: ReviewSummary = Field(default_factory=ReviewSummary)
    shipping: ShippingInfo = Field(default_factory=lambda: ShippingInfo(currency=Currency.EUR))

    # 4. Visuals & UI
    image_urls: List[HttpUrl] = Field(default_factory=list)
    brand: Optional[str] = None

    # 5. AI Internal Metadata (Rule 1)
    extraction_confidence: float = Field(1.0, ge=0, le=1)
    raw_relevance_score: float = Field(0.0, description="Initial match score from Agent 1")
    extracted_at: datetime = Field(default_factory=datetime.utcnow)

    @classmethod
    def from_scraped(
        cls,
        source_name: str,
        source_url: str,
        title: str,
        price: float,
        currency: Currency,
        brand: Optional[str] = None,
        model_number: Optional[str] = None,
        image_urls: Optional[List[str]] = None,
        specifications: Optional[Dict[str, Any]] = None,
        is_available: bool = True,
        extraction_confidence: float = 1.0,
    ) -> "Product":
        """
        Factory method to build a Product from Gemini's raw extraction output.
        Fills all non-extractable fields with safe defaults.
        """
        url_hash = hashlib.sha256(source_url.encode("utf-8")).hexdigest()

        return cls(
            id=url_hash,
            source_name=source_name,
            source_url=source_url,
            title=title,
            price=price,
            currency=currency,
            brand=brand,
            model_number=model_number,
            image_urls=image_urls or [],
            specifications=specifications or {},
            is_available=is_available,
            extraction_confidence=extraction_confidence,
            reviews=ReviewSummary(),
            shipping=ShippingInfo(currency=currency),
        )


class ProductListResponse(BaseModel):
    """Standardized wrapper for the 'Search' endpoint"""
    query_hash: str
    provider: str = "gemini-2.5-flash"
    items: List[Product]