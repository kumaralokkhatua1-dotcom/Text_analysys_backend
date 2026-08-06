from typing import Any

from pydantic import BaseModel, ConfigDict

from app.models.enums import BatchStatus


class BatchResponse(BaseModel):
    batch_id: str
    status: BatchStatus

    model_config = ConfigDict(from_attributes=True)


class BatchStatusResponse(BaseModel):
    batch_id: str
    status: BatchStatus
    total_items: int
    processed_items: int
    failed_items: int

    model_config = ConfigDict(from_attributes=True)


class BatchItemResponse(BaseModel):
    id: str
    text: str
    status: str
    result: dict[str, Any] | None = None
    error_message: str | None = None

    model_config = ConfigDict(from_attributes=True)


class BatchDetailsResponse(BaseModel):
    batch_id: str
    status: str
    total_items: int
    processed_items: int
    failed_items: int
    items: list[BatchItemResponse]

    model_config = ConfigDict(from_attributes=True)
