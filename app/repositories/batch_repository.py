from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger
from app.models.batch import Batch
from app.models.batch_item import BatchItem
from app.models.enums import BatchStatus, ItemStatus


class BatchRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------------------------------------------------------
    # Create Operations
    # ---------------------------------------------------------

    async def create_batch(
        self,
        tenant_id: str,
        total_items: int,
    ) -> Batch:

        logger.info("Creating batch record in database.")

        batch = Batch(
            tenant_id=tenant_id,
            total_items=total_items,
        )

        self.db.add(batch)
        await self.db.flush()

        logger.info("Batch created successfully. Batch ID: %s", batch.id)

        return batch

    async def create_batch_items(
        self,
        batch_id: str,
        texts: list[str],
    ) -> list[BatchItem]:

        logger.info("Creating %d batch item(s).", len(texts))

        batch_items = [
            BatchItem(
                batch_id=batch_id,
                item_index=index,
                text=text,
                status=ItemStatus.PENDING,
            )
            for index, text in enumerate(texts)
        ]

        self.db.add_all(batch_items)
        await self.db.flush()

        logger.info("Batch items inserted successfully.")

        return batch_items

    # ---------------------------------------------------------
    # Read Operations
    # ---------------------------------------------------------

    async def get_batch(
        self,
        batch_id: str,
    ) -> Batch | None:

        logger.info(
            "Fetching batch from database: %s",
            batch_id,
        )

        result = await self.db.execute(select(Batch).where(Batch.id == batch_id))

        batch = result.scalar_one_or_none()

        if batch:
            logger.info("Batch fetched successfully.")
        else:
            logger.warning("Batch not found in database.")

        return batch

    async def get_batch_items(
        self,
        batch_id: str,
    ) -> list[BatchItem]:

        logger.info(
            "Fetching batch items for batch: %s",
            batch_id,
        )

        result = await self.db.execute(
            select(BatchItem).where(BatchItem.batch_id == batch_id)
        )

        items = result.scalars().all()

        logger.info(
            "Fetched %d batch item(s).",
            len(items),
        )

        return items

    # ---------------------------------------------------------
    # Batch Updates
    # ---------------------------------------------------------

    async def update_batch_status(
        self,
        batch: Batch,
        status: BatchStatus,
    ) -> Batch:

        logger.info(
            "Updating batch status to %s",
            status,
        )

        batch.status = status

        await self.db.commit()
        await self.db.refresh(batch)

        logger.info("Batch status updated successfully.")

        return batch

    async def update_batch_counts(
        self,
        batch: Batch,
        processed: int,
        failed: int,
    ) -> Batch:

        logger.info(
            "Updating batch counts. Processed=%d Failed=%d",
            processed,
            failed,
        )

        batch.processed_items = processed
        batch.failed_items = failed

        await self.db.commit()
        await self.db.refresh(batch)

        logger.info("Batch counts updated successfully.")

        return batch

    # ---------------------------------------------------------
    # Batch Item Updates
    # ---------------------------------------------------------

    async def update_batch_item(
        self,
        item: BatchItem,
        status: ItemStatus,
        result: dict | None = None,
        error_message: str | None = None,
    ) -> BatchItem:

        logger.info(
            "Updating batch item: %s",
            item.id,
        )

        item.status = status
        item.result = result
        item.error_message = error_message

        await self.db.commit()
        await self.db.refresh(item)

        logger.info("Batch item updated successfully.")

        return item

    # ---------------------------------------------------------
    # Utility Methods
    # ---------------------------------------------------------

    async def commit(self):
        await self.db.commit()

    async def rollback(self):
        await self.db.rollback()

    async def flush(self):
        await self.db.flush()
