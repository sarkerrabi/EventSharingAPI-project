from pydantic import BaseModel
from typing import Optional


class EventCreate(BaseModel):
    title: str
    description: str
    location: str
    date: str  # Use ISO format (e.g., "2025-07-01T15:00:00Z")


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    date: Optional[str] = None
