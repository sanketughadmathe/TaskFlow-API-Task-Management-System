"""
Tests for Product API v1
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_product_v1(client: AsyncClient, sample_product_data):
    """Test creating a product via v1 API"""
    response = await client.post("/api/v1/products", json=sample_product_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == sample_product_data["name"]
    assert data["price"] == sample_product_data["price"]
    assert "id" in data
    assert "created_at" in data


@pytest.mark.asyncio
async def test_get_products_v1(client: AsyncClient, sample_product_data):
    """Test getting products list via v1 API"""
    # Create a product first
    await client.post("/api/v1/products", json=sample_product_data)

    # Get products
    response = await client.get("/api/v1/products")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["name"] == sample_product_data["name"]


@pytest.mark.asyncio
async def test_get_product_by_id_v1(client: AsyncClient, sample_product_data):
    """Test getting a single product by ID via v1 API"""
    # Create a product
    create_response = await client.post("/api/v1/products", json=sample_product_data)
    product_id = create_response.json()["id"]

    # Get the product
    response = await client.get(f"/api/v1/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id
    assert data["name"] == sample_product_data["name"]


@pytest.mark.asyncio
async def test_get_nonexistent_product_v1(client: AsyncClient):
    """Test getting a non-existent product via v1 API"""
    response = await client.get("/api/v1/products/999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_product_v1(client: AsyncClient, sample_product_data):
    """Test updating a product via v1 API"""
    # Create a product
    create_response = await client.post("/api/v1/products", json=sample_product_data)
    product_id = create_response.json()["id"]

    # Update the product
    update_data = {"name": "Updated Product", "price": 39.99}
    response = await client.put(f"/api/v1/products/{product_id}", json=update_data)
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Product"
    assert data["price"] == 39.99


@pytest.mark.asyncio
async def test_delete_product_v1(client: AsyncClient, sample_product_data):
    """Test deleting a product via v1 API"""
    # Create a product
    create_response = await client.post("/api/v1/products", json=sample_product_data)
    product_id = create_response.json()["id"]

    # Delete the product
    response = await client.delete(f"/api/v1/products/{product_id}")
    assert response.status_code == 204

    # Verify it's deleted
    get_response = await client.get(f"/api/v1/products/{product_id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_pagination_v1(client: AsyncClient, sample_product_data):
    """Test pagination parameters in v1 API"""
    # Create multiple products
    for i in range(5):
        data = sample_product_data.copy()
        data["name"] = f"Product {i}"
        await client.post("/api/v1/products", json=data)

    # Test with limit
    response = await client.get("/api/v1/products?limit=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

    # Test with skip
    response = await client.get("/api/v1/products?skip=2&limit=3")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
