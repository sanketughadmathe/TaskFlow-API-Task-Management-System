"""
Product V2 Specific Schemas - Paginated responses with metadata
"""
from typing import List, Generic, TypeVar
from pydantic import BaseModel, Field

from features.products.core.schemas import Product

T = TypeVar("T")


class PaginationMetadata(BaseModel):
    """Pagination metadata"""
    page: int = Field(..., ge=1, description="Current page number")
    page_size: int = Field(..., ge=1, le=100, description="Number of items per page")
    total_items: int = Field(..., ge=0, description="Total number of items")
    total_pages: int = Field(..., ge=0, description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_previous: bool = Field(..., description="Whether there is a previous page")


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response"""
    items: List[T]
    metadata: PaginationMetadata


class PaginatedProducts(PaginatedResponse[Product]):
    """Paginated product response"""
    pass
