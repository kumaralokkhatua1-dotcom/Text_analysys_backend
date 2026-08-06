from typing import Any

from pydantic import BaseModel, ConfigDict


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
