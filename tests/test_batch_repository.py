from unittest.mock import AsyncMock, MagicMock

import pytest

from app.models.enums import BatchStatus, ItemStatus
from app.repositories.batch_repository import BatchRepository
from app.services.batch_service import BatchService


@pytest.mark.asyncio
async def test_create_batch(db):

    repository = BatchRepository(db)

    batch = await repository.create_batch(
        tenant_id="tenant-001",
        total_items=3,
    )

    await db.commit()

    assert batch is not None
    assert batch.tenant_id == "tenant-001"
    assert batch.total_items == 3


@pytest.mark.asyncio
async def test_get_batch(db):

    repository = BatchRepository(db)

    batch = await repository.create_batch(
        tenant_id="tenant-001",
        total_items=2,
    )

    await db.commit()

    loaded = await repository.get_batch(batch.id)

    assert loaded is not None
    assert loaded.id == batch.id


@pytest.mark.asyncio
async def test_create_batch_items(db):

    repository = BatchRepository(db)

    batch = await repository.create_batch(
        tenant_id="tenant-001",
        total_items=2,
    )

    await repository.create_batch_items(
        batch_id=batch.id,
        texts=[
            "Hello",
            "FastAPI",
        ],
    )

    await db.commit()

    items = await repository.get_batch_items(batch.id)

    assert len(items) == 2

    assert items[0].text == "Hello"

    assert items[1].text == "FastAPI"


@pytest.mark.asyncio
async def test_update_batch_status(db):

    repository = BatchRepository(db)

    batch = await repository.create_batch(
        tenant_id="tenant-001",
        total_items=5,
    )

    updated = await repository.update_batch_status(
        batch=batch,
        status=BatchStatus.PROCESSING,
    )

    assert updated.status == BatchStatus.PROCESSING


@pytest.mark.asyncio
async def test_update_batch_counts(db):

    repository = BatchRepository(db)

    batch = await repository.create_batch(
        tenant_id="tenant-001",
        total_items=10,
    )

    updated = await repository.update_batch_counts(
        batch=batch,
        processed=8,
        failed=2,
    )

    assert updated.processed_items == 8
    assert updated.failed_items == 2


@pytest.mark.asyncio
async def test_update_batch_item(db):

    repository = BatchRepository(db)

    batch = await repository.create_batch(
        tenant_id="tenant-001",
        total_items=1,
    )

    await repository.create_batch_items(
        batch_id=batch.id,
        texts=["Hello World"],
    )

    items = await repository.get_batch_items(batch.id)

    item = items[0]

    updated = await repository.update_batch_item(
        item=item,
        status=ItemStatus.COMPLETED,
        result={
            "sentiment": "positive",
            "score": 0.98,
        },
    )

    assert updated.status == ItemStatus.COMPLETED
    assert updated.result["sentiment"] == "positive"
    assert updated.result["score"] == 0.98


@pytest.mark.asyncio
async def test_create_batch():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    print(service)
