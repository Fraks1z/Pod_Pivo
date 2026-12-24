from typing import Literal
from pydantic import BaseModel, Field

class TitleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    original_name: str | None = Field(default=None, max_length=200)
    kind: Literal["movie", "series", "anime"]
    year: int | None = Field(default=None, ge=1888, le=2100)
    description: str | None = None
    poster_url: str | None = Field(default=None, max_length=500)
    genre_ids: list[int] = Field(default_factory=list)

class TitleUpdate(TitleCreate):
    pass

class TitleOut(BaseModel):
    id: int
    name: str
    original_name: str | None
    kind: str
    year: int | None
    description: str | None
    poster_url: str | None
    genre_ids: list[int] = Field(default_factory=list)

    model_config = {"from_attributes": True}