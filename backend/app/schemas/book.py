from enum import Enum
from uuid import UUID
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, condecimal, constr, conint


class ContributorInput(BaseModel):
    contributor_id: UUID
    role: Literal["author", "editor", "illustrator"]


class BookCreate(BaseModel):
    title: constr(min_length=1, max_length=255)
    rating: Optional[condecimal(ge=0, le=10)] = None
    description: Optional[constr(max_length=2000)] = None
    published_year: Optional[conint(ge=1450, le=2100)] = None
    genre_ids: Optional[List[UUID]] = None
    contributors: Optional[List[ContributorInput]] = None


class BookUpdate(BaseModel):
    title: Optional[constr(min_length=1, max_length=255)] = None
    rating: Optional[condecimal(ge=0, le=10)] = None
    description: Optional[constr(max_length=2000)] = None
    published_year: Optional[conint(ge=1450, le=2100)] = None
    genre_ids: Optional[List[UUID]] = None
    contributors: Optional[List[ContributorInput]] = None


class BookOut(BaseModel):
    id: UUID
    title: str
    rating: Optional[float]
    description: Optional[str]
    published_year: Optional[int]
    genres: Optional[List[str]] = []
    contributors: Optional[List[dict]] = []


class SortField(str, Enum):
    title = "title"
    rating = "rating"
    published_year = "published_year"


class Order(str, Enum):
    asc = "asc"
    desc = "desc"
