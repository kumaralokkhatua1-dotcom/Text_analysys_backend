from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import logger
from app.models.idempotency import Idempotency


class IdempotencyRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_key(
        self,
        tenant_id: str,
        idempotency_key: str,
    ) -> Idempotency | None:

        logger.info(
            "Checking idempotency key: %s",
            idempotency_key,
        )

        result = await self.db.execute(
            select(Idempotency).where(
                Idempotency.tenant_id == tenant_id,
                Idempotency.idempotency_key == idempotency_key,
            )
        )
        record = result.scalar_one_or_none()
        if record:
            logger.info("Idempotency key found.")
        else:
            logger.info("Idempotency key not found.")
        return record

    async def create(
        self,
        tenant_id: str,
        idempotency_key: str,
        payload_hash: str,
        batch_id: str,
    ) -> Idempotency:

        logger.info("Creating idempotency record.")

        record = Idempotency(
            tenant_id=tenant_id,
            idempotency_key=idempotency_key,
            payload_hash=payload_hash,
            batch_id=batch_id,
        )

        self.db.add(record)

        await self.db.flush()

        logger.info("Batch items fetched successfully.")
        return record
