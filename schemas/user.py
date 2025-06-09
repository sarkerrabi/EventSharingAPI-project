from pydantic import BaseModel, EmailStr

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

class Token(BaseModel):
    access_token: str
    token_type: str