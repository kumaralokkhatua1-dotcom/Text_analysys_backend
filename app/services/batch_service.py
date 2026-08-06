from fastapi import HTTPException, status

from app.core.logger import logger
from app.models.batch import Batch
from app.repositories.batch_repository import BatchRepository
from app.repositories.idempotency_repository import IdempotencyRepository
from app.schemas.batch_response import (BatchDetailsResponse,
                                        BatchItemResponse, BatchStatusResponse)
from app.utils.hash import generate_payload_hash
from app.workers.tasks import process_batch


class BatchService:
    def __init__(
        self,
        batch_repository: BatchRepository,
        idempotency_repository: IdempotencyRepository,
    ):
        self.batch_repository = batch_repository
        self.idempotency_repository = idempotency_repository

    # ============================================================
    # CREATE BATCH
    # ============================================================

    async def create_batch(
        self,
        tenant_id: str,
        idempotency_key: str,
        texts: list[str],
    ) -> Batch:

        payload_hash = generate_payload_hash(texts)

        logger.info(
            "Creating batch for tenant '%s' with %d text(s).",
            tenant_id,
            len(texts),
        )

        try:
            # ----------------------------------------------------
            # 1. Check Idempotency
            # ----------------------------------------------------

            existing_record = await self.idempotency_repository.get_by_key(
                tenant_id=tenant_id,
                idempotency_key=idempotency_key,
            )

            if existing_record:
                logger.info(
                    "Existing idempotency key found: %s",
                    idempotency_key,
                )

            if existing_record:

                # Same key but different payload
                if existing_record.payload_hash != payload_hash:
                    logger.warning(
                        "Payload mismatch for idempotency key: %s",
                        idempotency_key,
                    )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=(
                            "Idempotency-Key has already been used "
                            "with a different payload."
                        ),
                    )

                # Same key + same payload
                # Return the previously created batch
                batch = await self.batch_repository.get_batch(
                    existing_record.batch_id,
                )

                if batch is None:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Batch associated with Idempotency-Key not found.",
                    )

                return batch

            # ----------------------------------------------------
            # 2. Create Batch
            # ----------------------------------------------------

            batch = await self.batch_repository.create_batch(
                tenant_id=tenant_id,
                total_items=len(texts),
            )

            # ----------------------------------------------------
            # 3. Create Batch Items
            # ----------------------------------------------------

            await self.batch_repository.create_batch_items(
                batch_id=batch.id,
                texts=texts,
            )

            logger.info(
                "%d batch item(s) created.",
                len(texts),
            )

            # ----------------------------------------------------
            # 4. Save Idempotency Record
            # ----------------------------------------------------

            await self.idempotency_repository.create(
                tenant_id=tenant_id,
                idempotency_key=idempotency_key,
                payload_hash=payload_hash,
                batch_id=batch.id,
            )

            logger.info(
                "Idempotency record created for batch %s",
                batch.id,
            )

            # ----------------------------------------------------
            # 5. Commit Transaction
            # ----------------------------------------------------

            await self.batch_repository.db.commit()

            logger.info("Database transaction committed.")

            # ----------------------------------------------------
            # 6. Queue Celery Task
            # ----------------------------------------------------

            try:
                process_batch.delay(batch.id)

                logger.info(
                    "Celery task queued for batch %s",
                    batch.id,
                )

            except Exception as exc:
                # Temporary because Redis is not running locally.
                # Remove this try/except when Redis/Docker is configured.
                logger.error(
                    "Failed to queue Celery task for batch %s: %s",
                    batch.id,
                    str(exc),
                )

            return batch
        except HTTPException as exc:

            logger.warning(
                "HTTP Exception: %s",
                exc.detail,
            )

            await self.batch_repository.db.rollback()
            raise

        except Exception as exc:

            logger.exception("Unexpected error while creating batch.")

            await self.batch_repository.db.rollback()
            raise

    # ============================================================
    # GET BATCH STATUS
    # ============================================================

    async def get_batch(
        self,
        batch_id: str,
    ) -> BatchStatusResponse:
        logger.info(
            "Fetching batch: %s",
            batch_id,
        )
        batch = await self.batch_repository.get_batch(
            batch_id,
        )

        if batch is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Batch not found",
            )

        return BatchStatusResponse(
            batch_id=batch.id,
            status=batch.status,
            total_items=batch.total_items,
            processed_items=batch.processed_items,
            failed_items=batch.failed_items,
        )

    # ============================================================
    # GET BATCH DETAILS + ITEMS + RESULTS
    # ============================================================

    async def get_batch_details(
        self,
        batch_id: str,
    ) -> BatchDetailsResponse:

        # --------------------------------------------------------
        # 1. Get Batch
        # --------------------------------------------------------

        batch = await self.batch_repository.get_batch(
            batch_id,
        )

        if batch is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Batch not found",
            )

        # --------------------------------------------------------
        # 2. Get Batch Items
        # --------------------------------------------------------

        items = await self.batch_repository.get_batch_items(
            batch.id,
        )

        # --------------------------------------------------------
        # 3. Build Item Response
        # --------------------------------------------------------

        item_responses = [
            BatchItemResponse(
                id=item.id,
                text=item.text,
                status=item.status,
                result=item.result,
                error_message=item.error_message,
            )
            for item in items
        ]

        # --------------------------------------------------------
        # 4. Build Batch Details Response
        # --------------------------------------------------------

        return BatchDetailsResponse(
            batch_id=batch.id,
            status=batch.status,
            total_items=batch.total_items,
            processed_items=batch.processed_items,
            failed_items=batch.failed_items,
            items=item_responses,
        )
