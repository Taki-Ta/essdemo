from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Relation(str, Enum):
    LIKE = "like"
    EQUAL = "equal"


class QueryBuild(BaseModel):
    field: Literal["username", "email"] | None = None
    value: str | None = None
    relation: Relation = Relation.EQUAL
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)
