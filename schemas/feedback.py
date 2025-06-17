from pydantic import BaseModel, Field, HttpUrl
from typing import Optional

class FeedbackCreate(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None
    image_url: Optional[HttpUrl] = None
    anonymous: bool = False