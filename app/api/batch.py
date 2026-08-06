from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.batch_repository import BatchRepository
from app.repositories.idempotency_repository import IdempotencyRepository
from app.schemas.batch_request import BatchRequest
from app.schemas.batch_response import (
    BatchResponse,
    BatchDetailsResponse,
    BatchItemResponse,
)
from app.services.batch_service import BatchService

router = APIRouter(
    prefix="/batches",
    tags=["Batches"],
)


@router.post(
    "",
    response_model=BatchResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_batch(
    request: BatchRequest,
    db: AsyncSession = Depends(get_db),
    x_tenant_id: str = Header(..., alias="X-Tenant-ID"),
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
):
    # Validate Tenant ID
    if not x_tenant_id.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant-ID header is required.",
        )

    # Validate Idempotency Key
    if not idempotency_key.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Idempotency-Key header is required.",
        )

    # Initialize repositories
    batch_repository = BatchRepository(db)
    idempotency_repository = IdempotencyRepository(db)

    # Initialize service
    service = BatchService(
        batch_repository=batch_repository,
        idempotency_repository=idempotency_repository,
    )

    # Create batch
    batch = await service.create_batch(
        tenant_id=x_tenant_id,
        idempotency_key=idempotency_key,
        texts=request.texts,
    )

    # Return response
    return BatchResponse(
        batch_id=batch.id,
        status=batch.status,
    )


@router.get("/{batch_id}", response_model=BatchDetailsResponse)
async def get_batch(
    batch_id: str,
    db: AsyncSession = Depends(get_db),
):
    batch_repository = BatchRepository(db)

    batch = await batch_repository.get_batch(batch_id)

    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Batch not found.",
        )

    items = await batch_repository.get_batch_items(batch_id)

    return BatchDetailsResponse(
        batch_id=batch.id,
        status=batch.status,
        total_items=batch.total_items,
        processed_items=batch.processed_items,
        failed_items=batch.failed_items,
        items=[
            BatchItemResponse(
                id=item.id,
                text=item.text,
                status=item.status,
                result=item.result,
                error_message=item.error_message,
            )
            for item in items
        ],
    )
