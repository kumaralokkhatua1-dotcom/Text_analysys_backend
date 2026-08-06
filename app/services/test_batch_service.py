from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException

from app.models.batch import Batch
from app.models.enums import BatchStatus
from app.services.batch_service import BatchService


@pytest.mark.asyncio
async def test_create_batch_service():

    # Create fake repositories
    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    # Create service object
    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    # Verify service is created
    assert service is not None


@pytest.mark.asyncio
async def test_create_batch_success():

    # Fake repositories
    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    # Create fake batch object
    fake_batch = MagicMock(spec=Batch)
    fake_batch.id = "batch-123"

    # Mock repository methods
    idempotency_repository.get_by_key.return_value = None

    batch_repository.create_batch.return_value = fake_batch

    batch_repository.create_batch_items.return_value = []

    batch_repository.db.commit = AsyncMock()

    idempotency_repository.create.return_value = MagicMock()

    # Create service
    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    # Prevent Celery from running
    with patch("app.services.batch_service.process_batch.delay"):

        result = await service.create_batch(
            tenant_id="tenant-001",
            idempotency_key="abc123",
            texts=[
                "Hello",
                "World",
            ],
        )

    assert result == fake_batch


@pytest.mark.asyncio
async def test_create_batch_existing_idempotency():

    # Fake repositories
    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    # Existing idempotency record
    existing_record = MagicMock()
    existing_record.payload_hash = "same_hash"
    existing_record.batch_id = "batch-123"

    # Existing batch
    existing_batch = MagicMock(spec=Batch)
    existing_batch.id = "batch-123"

    # Mock repository methods
    idempotency_repository.get_by_key.return_value = existing_record

    batch_repository.get_batch.return_value = existing_batch

    # Create service
    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    # Patch the payload hash so it matches
    with patch(
        "app.services.batch_service.generate_payload_hash",
        return_value="same_hash",
    ):

        result = await service.create_batch(
            tenant_id="tenant-001",
            idempotency_key="abc123",
            texts=["Hello"],
        )

    assert result == existing_batch


@pytest.mark.asyncio
async def test_create_batch_payload_mismatch():

    # Fake repositories
    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    # Existing idempotency record
    existing_record = MagicMock()
    existing_record.payload_hash = "old_hash"

    idempotency_repository.get_by_key.return_value = existing_record

    batch_repository.db.rollback = AsyncMock()

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    # Make generate_payload_hash return a different hash
    with patch(
        "app.services.batch_service.generate_payload_hash",
        return_value="new_hash",
    ):

        with pytest.raises(HTTPException) as exc:

            await service.create_batch(
                tenant_id="tenant-001",
                idempotency_key="abc123",
                texts=["Different Text"],
            )

    assert exc.value.status_code == 409


@pytest.mark.asyncio
async def test_get_batch_success():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    fake_batch = MagicMock()

    fake_batch.id = "batch-001"
    fake_batch.status = BatchStatus.COMPLETED
    fake_batch.total_items = 10
    fake_batch.processed_items = 9
    fake_batch.failed_items = 1

    batch_repository.get_batch.return_value = fake_batch

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    result = await service.get_batch("batch-001")

    assert result.batch_id == "batch-001"
    assert result.status == BatchStatus.COMPLETED
    assert result.total_items == 10
    assert result.processed_items == 9
    assert result.failed_items == 1

    batch_repository.get_batch.assert_awaited_once_with("batch-001")


@pytest.mark.asyncio
async def test_get_batch_not_found():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    batch_repository.get_batch.return_value = None

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    with pytest.raises(HTTPException) as exc:

        await service.get_batch("unknown-id")

    assert exc.value.status_code == 404
    assert exc.value.detail == "Batch not found"

    batch_repository.get_batch.assert_awaited_once_with("unknown-id")


@pytest.mark.asyncio
async def test_get_batch_details_success():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    # Fake Batch
    fake_batch = MagicMock()
    fake_batch.id = "batch-001"
    fake_batch.status = BatchStatus.COMPLETED
    fake_batch.total_items = 2
    fake_batch.processed_items = 2
    fake_batch.failed_items = 0

    # Fake Batch Items
    item1 = MagicMock()
    item1.id = "item-1"
    item1.text = "Hello"
    item1.status = "COMPLETED"
    item1.result = {"sentiment": "positive"}
    item1.error_message = None

    item2 = MagicMock()
    item2.id = "item-2"
    item2.text = "World"
    item2.status = "COMPLETED"
    item2.result = {"sentiment": "neutral"}
    item2.error_message = None

    batch_repository.get_batch.return_value = fake_batch
    batch_repository.get_batch_items.return_value = [
        item1,
        item2,
    ]

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    result = await service.get_batch_details("batch-001")

    assert result.batch_id == "batch-001"
    assert result.total_items == 2
    assert len(result.items) == 2

    assert result.items[0].text == "Hello"
    assert result.items[1].text == "World"

    batch_repository.get_batch.assert_awaited_once_with("batch-001")
    batch_repository.get_batch_items.assert_awaited_once_with("batch-001")


@pytest.mark.asyncio
async def test_get_batch_details_not_found():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    batch_repository.get_batch.return_value = None

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    with pytest.raises(HTTPException) as exc:

        await service.get_batch_details("unknown-id")

    assert exc.value.status_code == 404
    assert exc.value.detail == "Batch not found"

    batch_repository.get_batch.assert_awaited_once_with("unknown-id")


@pytest.mark.asyncio
async def test_create_batch_rollback_on_exception():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    idempotency_repository.get_by_key.return_value = None

    # Force create_batch() to fail
    batch_repository.create_batch.side_effect = Exception("Database Error")

    batch_repository.db.rollback = AsyncMock()

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    with pytest.raises(Exception):

        await service.create_batch(
            tenant_id="tenant-001",
            idempotency_key="abc123",
            texts=["Hello"],
        )

    batch_repository.db.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_create_batch_calls_celery():

    batch_repository = AsyncMock()
    idempotency_repository = AsyncMock()

    fake_batch = MagicMock()
    fake_batch.id = "batch-123"

    idempotency_repository.get_by_key.return_value = None

    batch_repository.create_batch.return_value = fake_batch

    batch_repository.create_batch_items.return_value = []

    batch_repository.db.commit = AsyncMock()

    idempotency_repository.create.return_value = MagicMock()

    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    with patch("app.services.batch_service.process_batch.delay") as mock_delay:

        await service.create_batch(
            tenant_id="tenant-001",
            idempotency_key="abc123",
            texts=["Hello"],
        )

        mock_delay.assert_called_once_with("batch-123")
