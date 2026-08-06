import uuid

from sqlalchemy import Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.base import TimestampMixin
from app.models.enums import BatchStatus


class Batch(Base, TimestampMixin):
    __tablename__ = "batches"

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

    status: Mapped[BatchStatus] = mapped_column(
        Enum(BatchStatus),
        default=BatchStatus.PENDING,
        nullable=False,
    )

    total_items: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    processed_items: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    failed_items: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    items: Mapped[list["BatchItem"]] = relationship(
        back_populates="batch",
        cascade="all, delete-orphan",
    )

    idempotency_records: Mapped[list["Idempotency"]] = relationship(
        back_populates="batch",
        cascade="all, delete-orphan",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )
