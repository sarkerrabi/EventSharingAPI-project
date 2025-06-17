from pydantic import BaseModel, HttpUrl
from typing import Optional, List


class EventCreate(BaseModel):
    title: str
    description: str
    address: str
    city: str
    country: str
    postcode: str
    start_date: str  # ISO 8601 format: "2025-07-01T15:00:00Z"
    end_date: str    # same format
    category: str
    cover_image: Optional[HttpUrl] = None  # optional URL
    tags: Optional[List[str]] = []


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    date: Optional[str] = None
