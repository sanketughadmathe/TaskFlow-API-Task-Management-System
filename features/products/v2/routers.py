"""
Product API v2 - Paginated responses with metadata
"""
import math
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database.session import get_db
from features.products.core.services import ProductService
from features.products.core.schemas import Product, ProductCreate, ProductUpdate
from features.products.v2.schemas import PaginatedProducts, PaginationMetadata

router = APIRouter()
product_service = ProductService()


@router.get("", response_model=PaginatedProducts)
async def get_products(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    session: AsyncSession = Depends(get_db),
):
    """
    Get all products (V2 - Paginated with metadata)
    """
    # Calculate pagination
    skip = (page - 1) * page_size

    # Get products and total count
    products = await product_service.get_products(session, skip=skip, limit=page_size)
    total_items = await product_service.count_products(session)

    # Calculate metadata
    total_pages = math.ceil(total_items / page_size) if total_items > 0 else 0

    metadata = PaginationMetadata(
        page=page,
        page_size=page_size,
        total_items=total_items,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_previous=page > 1,
    )

    return PaginatedProducts(items=products, metadata=metadata)


@router.get("/{product_id}", response_model=Product)
async def get_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
):
    """
    Get a single product by ID
    """
    product = await product_service.get_product_by_id(session, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )
    return product


@router.post("", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    session: AsyncSession = Depends(get_db),
):
    """
    Create a new product
    """
    product = await product_service.create_product(session, product_data)
    return product


@router.put("/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    session: AsyncSession = Depends(get_db),
):
    """
    Update an existing product
    """
    product = await product_service.update_product(session, product_id, product_data)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    session: AsyncSession = Depends(get_db),
):
    """
    Delete a product
    """
    deleted = await product_service.delete_product(session, product_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )
