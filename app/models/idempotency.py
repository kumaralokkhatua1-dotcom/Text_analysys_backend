import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import TimestampMixin


class Idempotency(Base, TimestampMixin):
    __tablename__ = "idempotency_keys"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    tenant_id: Mapped[str] = mapped_column(
        String,
        nullable=False,
        index=True,
    )

    idempotency_key: Mapped[str] = mapped_column(
        String,
        nullable=False,
        index=True,
    )

    payload_hash: Mapped[str] = mapped_column(
        String,
        nullable=False,
    )

    batch_id: Mapped[str] = mapped_column(
        ForeignKey("batches.id"),
        nullable=False,
        unique=True,
    )

    batch: Mapped["Batch"] = relationship(
        back_populates="idempotency_records",
    )
