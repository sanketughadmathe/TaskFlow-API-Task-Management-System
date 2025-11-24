"""
Product API v1 - Simple list responses
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from features.products.core.schemas import Product, ProductCreate, ProductUpdate
from features.products.core.services import ProductService
from shared.database.session import get_db

router = APIRouter()
product_service = ProductService()


@router.get("", response_model=List[Product])
async def get_products(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_db),
):
    """
    Get all products (V1 - Simple list)
    """
    products = await product_service.get_products(session, skip=skip, limit=limit)
    return products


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
