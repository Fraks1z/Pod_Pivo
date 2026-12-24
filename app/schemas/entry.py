from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

EntryStatus = Literal["planned", "watching", "completed", "dropped"]

class EntryCreate(BaseModel):
    title_id: int
    status: EntryStatus = "planned"
    rating: int | None = Field(default=None, ge=1, le=10)
    review: str | None = Field(default=None, max_length=2000)

class EntryUpdate(BaseModel):
    status: EntryStatus | None = None
    rating: int | None = Field(default=None, ge=1, le=10)
    review: str | None = Field(default=None, max_length=2000)

class EntryOut(BaseModel):
    id: int
    title_id: int
    status: str
    rating: int | None
    review: str | None
    updated_at: datetime

    model_config = {"from_attributes": True}