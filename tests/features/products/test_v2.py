"""
Tests for Product API v2
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_products_v2_paginated(client: AsyncClient, sample_product_data):
    """Test getting paginated products via v2 API"""
    # Create multiple products
    for i in range(15):
        data = sample_product_data.copy()
        data["name"] = f"Product {i}"
        await client.post("/api/v2/products", json=data)

    # Test first page
    response = await client.get("/api/v2/products?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()

    # Verify structure
    assert "items" in data
    assert "metadata" in data

    # Verify items
    assert len(data["items"]) == 10

    # Verify metadata
    metadata = data["metadata"]
    assert metadata["page"] == 1
    assert metadata["page_size"] == 10
    assert metadata["total_items"] == 15
    assert metadata["total_pages"] == 2
    assert metadata["has_next"] is True
    assert metadata["has_previous"] is False


@pytest.mark.asyncio
async def test_get_products_v2_second_page(client: AsyncClient, sample_product_data):
    """Test getting second page via v2 API"""
    # Create products
    for i in range(15):
        data = sample_product_data.copy()
        data["name"] = f"Product {i}"
        await client.post("/api/v2/products", json=data)

    # Test second page
    response = await client.get("/api/v2/products?page=2&page_size=10")
    assert response.status_code == 200
    data = response.json()

    # Verify items (should have 5 remaining)
    assert len(data["items"]) == 5

    # Verify metadata
    metadata = data["metadata"]
    assert metadata["page"] == 2
    assert metadata["has_next"] is False
    assert metadata["has_previous"] is True


@pytest.mark.asyncio
async def test_get_products_v2_empty(client: AsyncClient):
    """Test getting products when database is empty via v2 API"""
    response = await client.get("/api/v2/products?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()

    assert data["items"] == []
    assert data["metadata"]["total_items"] == 0
    assert data["metadata"]["total_pages"] == 0


@pytest.mark.asyncio
async def test_create_product_v2(client: AsyncClient, sample_product_data):
    """Test creating a product via v2 API"""
    response = await client.post("/api/v2/products", json=sample_product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == sample_product_data["name"]
    assert "id" in data


@pytest.mark.asyncio
async def test_get_product_by_id_v2(client: AsyncClient, sample_product_data):
    """Test getting a single product by ID via v2 API"""
    # Create a product
    create_response = await client.post("/api/v2/products", json=sample_product_data)
    product_id = create_response.json()["id"]

    # Get the product
    response = await client.get(f"/api/v2/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id


@pytest.mark.asyncio
async def test_update_product_v2(client: AsyncClient, sample_product_data):
    """Test updating a product via v2 API"""
    # Create a product
    create_response = await client.post("/api/v2/products", json=sample_product_data)
    product_id = create_response.json()["id"]

    # Update the product
    update_data = {"name": "Updated Product V2"}
    response = await client.put(f"/api/v2/products/{product_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Product V2"


@pytest.mark.asyncio
async def test_delete_product_v2(client: AsyncClient, sample_product_data):
    """Test deleting a product via v2 API"""
    # Create a product
    create_response = await client.post("/api/v2/products", json=sample_product_data)
    product_id = create_response.json()["id"]

    # Delete the product
    response = await client.delete(f"/api/v2/products/{product_id}")
    assert response.status_code == 204
