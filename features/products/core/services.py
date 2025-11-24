"""
Product Service - Version-agnostic Business Logic
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from features.products.core.models import Product
from features.products.core.schemas import ProductCreate, ProductUpdate


class ProductService:
    """Core product service shared across versions"""

    async def get_products(
        self, session: AsyncSession, skip: int = 0, limit: int = 100
    ) -> List[Product]:
        """Get all products with pagination"""
        result = await session.execute(
            select(Product).offset(skip).limit(limit).order_by(Product.id)
        )
        return list(result.scalars().all())

    async def get_product_by_id(
        self, session: AsyncSession, product_id: int
    ) -> Optional[Product]:
        """Get a single product by ID"""
        result = await session.execute(
            select(Product).where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def create_product(
        self, session: AsyncSession, product_data: ProductCreate
    ) -> Product:
        """Create a new product"""
        product = Product(**product_data.model_dump())
        session.add(product)
        await session.flush()
        await session.refresh(product)
        return product

    async def update_product(
        self, session: AsyncSession, product_id: int, product_data: ProductUpdate
    ) -> Optional[Product]:
        """Update an existing product"""
        product = await self.get_product_by_id(session, product_id)
        if not product:
            return None

        update_data = product_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)

        await session.flush()
        await session.refresh(product)
        return product

    async def delete_product(
        self, session: AsyncSession, product_id: int
    ) -> bool:
        """Delete a product"""
        product = await self.get_product_by_id(session, product_id)
        if not product:
            return False

        await session.delete(product)
        await session.flush()
        return True

    async def count_products(self, session: AsyncSession) -> int:
        """Count total number of products"""
        result = await session.execute(select(Product))
        return len(list(result.scalars().all()))
