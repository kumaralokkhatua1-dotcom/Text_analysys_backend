from unittest.mock import patch

import pytest
from fastapi import HTTPException

from app.repositories.batch_repository import BatchRepository
from app.repositories.idempotency_repository import IdempotencyRepository
from app.services.batch_service import BatchService


@patch("app.services.batch_service.process_batch.delay")
@pytest.mark.asyncio
async def test_create_batch(mock_delay, db):

    batch_repository = BatchRepository(db)
    idempotency_repository = IdempotencyRepository(db)

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    batch = await service.create_batch(
        tenant_id="tenant-001",
        idempotency_key="test-key-001",
        texts=[
            "Hello",
            "FastAPI",
        ],
    )

    assert batch is not None
    assert batch.tenant_id == "tenant-001"
    assert batch.total_items == 2


@pytest.mark.asyncio
async def test_same_idempotency_key_returns_existing_batch(db):

    batch_repository = BatchRepository(db)
    idempotency_repository = IdempotencyRepository(db)

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    batch1 = await service.create_batch(
        tenant_id="tenant-001",
        idempotency_key="same-key",
        texts=["Hello"],
    )

    batch2 = await service.create_batch(
        tenant_id="tenant-001",
        idempotency_key="same-key",
        texts=["Hello"],
    )

    assert batch1.id == batch2.id


@pytest.mark.asyncio
async def test_same_key_different_payload(db):

    batch_repository = BatchRepository(db)
    idempotency_repository = IdempotencyRepository(db)

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    await service.create_batch(
        tenant_id="tenant-001",
        idempotency_key="conflict-key",
        texts=["Hello"],
    )

    with pytest.raises(HTTPException) as exc:

        await service.create_batch(
            tenant_id="tenant-001",
            idempotency_key="conflict-key",
            texts=["Different Text"],
        )

    assert exc.value.status_code == 409
