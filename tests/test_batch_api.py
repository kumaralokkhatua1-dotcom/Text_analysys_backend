import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_root():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.get("/")

    assert response.status_code == 200

    assert response.json() == {"message": "Text Analysis API is running."}


@pytest.mark.asyncio
async def test_create_batch():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
                "Idempotency-Key": "api-test-key-001",
            },
            json={
                "texts": [
                    "Hello World",
                    "FastAPI Testing",
                ],
            },
        )

    assert response.status_code == 201

    data = response.json()

    assert "batch_id" in data


@pytest.mark.asyncio
async def test_get_batch():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        create_response = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
                "Idempotency-Key": "api-test-key-002",
            },
            json={
                "tenant_id": "tenant-001",
                "texts": [
                    "Python",
                    "FastAPI",
                ],
            },
        )

        assert create_response.status_code == 201

        batch_id = create_response.json()["batch_id"]

        response = await client.get(f"/batches/{batch_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["batch_id"] == batch_id


@pytest.mark.asyncio
async def test_same_idempotency_key_returns_same_batch():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        headers = {
            "X-Tenant-ID": "tenant-001",
            "Idempotency-Key": "same-key-001",
        }

        payload = {
            "texts": [
                "Hello",
                "FastAPI",
            ]
        }

        response1 = await client.post(
            "/batches",
            headers=headers,
            json=payload,
        )

        assert response1.status_code == 201

        response2 = await client.post(
            "/batches",
            headers=headers,
            json=payload,
        )

        assert response2.status_code == 201

        assert response1.json()["batch_id"] == response2.json()["batch_id"]


@pytest.mark.asyncio
async def test_same_key_different_payload_returns_409():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        headers = {
            "X-Tenant-ID": "tenant-001",
            "Idempotency-Key": "conflict-key",
        }

        response1 = await client.post(
            "/batches",
            headers=headers,
            json={
                "texts": [
                    "Hello",
                ]
            },
        )

        assert response1.status_code == 201

        response2 = await client.post(
            "/batches",
            headers=headers,
            json={
                "texts": [
                    "Different Text",
                ]
            },
        )

        assert response2.status_code == 409


@pytest.mark.asyncio
async def test_different_idempotency_keys_create_new_batches():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        payload = {
            "texts": [
                "Python",
                "FastAPI",
            ]
        }

        response1 = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
                "Idempotency-Key": "key-001",
            },
            json=payload,
        )

        response2 = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
                "Idempotency-Key": "key-002",
            },
            json=payload,
        )

        assert response1.status_code == 201
        assert response2.status_code == 201

        assert response1.json()["batch_id"] != response2.json()["batch_id"]


@pytest.mark.asyncio
async def test_missing_tenant_header():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.post(
            "/batches",
            headers={
                "Idempotency-Key": "missing-tenant",
            },
            json={"texts": ["Hello World"]},
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_missing_idempotency_key():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
            },
            json={"texts": ["Hello"]},
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_empty_request_body():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
                "Idempotency-Key": "empty-body",
            },
            json={},
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_batch_not_found():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.get("/batches/not-found-id")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_invalid_texts_type():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.post(
            "/batches",
            headers={
                "X-Tenant-ID": "tenant-001",
                "Idempotency-Key": "invalid-type",
            },
            json={"texts": "Hello World"},
        )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_health():

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:

        response = await client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"

    assert data["service"] == "text-analysis-api"

    assert data["database"] == "connected"
