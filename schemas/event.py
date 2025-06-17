from pydantic import BaseModel, HttpUrl, model_validator, Field
from typing import Optional, List
from datetime import datetime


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
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postcode: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    category: Optional[str] = None
    cover_image: Optional[HttpUrl] = None
    tags: Optional[List[str]] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @model_validator(mode='after')
    def check_dates(self) -> 'EventUpdate':
        if self.start_date and self.end_date:
            if self.end_date < self.start_date:
                raise ValueError("end_date cannot be earlier than start_date")
        return self

    class Config:
        extra = "forbid"