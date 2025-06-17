import datetime

from pydantic import BaseModel, HttpUrl, root_validator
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
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postcode: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    category: Optional[str] = None
    cover_image: Optional[HttpUrl] = None
    tags: Optional[List[str]] = None

    @root_validator
    def check_dates(cls, values):
        """
        Ensures that if both start_date and end_date are provided,
        end_date is not earlier than start_date.
        """
        start_date, end_date = values.get('start_date'), values.get('end_date')

        # This validator only runs if both dates are being updated together
        if start_date and end_date:
            if end_date < start_date:
                raise ValueError("end_date cannot be earlier than start_date")
        return values

    class Config:
        # Prevents users from sending extra fields not defined in the model
        extra = "forbid"