from pydantic import BaseModel, EmailStr
from pydantic import BaseModel
from typing import List, Optional


class SignUpModel(BaseModel):
    email: EmailStr
    password: str
    name: str
    dob: str
    current_address: str
    current_postcode: str
    birth_place: str
    birth_address: str
    birth_postcode: str
    role: Optional[str] = "user"

class Token(BaseModel):
    access_token: str
    token_type: str


class UserUpdateModel(BaseModel):
    name: str
    birth_place: str
    current_address: str


class PreferencesModel(BaseModel):
    favorite_categories: List[str]