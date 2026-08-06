from pydantic import BaseModel, Field


class BatchRequest(BaseModel):
    texts: list[str] = Field(
        ...,
        min_length=1,
        description="List of text items to analyze.",
    )
