from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from core.config import settings
from schemas.user import UserUpdateModel, PreferencesModel
from db.mongodb import users_collection

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = users_collection.find_one({"email": email})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")


@router.get("/users/me")
def get_user_profile(current_user=Depends(get_current_user)):
    profile = {
        "email": current_user["email"],
        "name": current_user.get("name"),
        "birth_place": current_user.get("birth_place"),
        "current_address": current_user.get("current_address"),
    }
    return {
        "status": "success",
        "message": "User profile retrieved",
        "data": profile
    }


@router.put("/users/me")
def update_user_profile(update: UserUpdateModel, current_user=Depends(get_current_user)):
    users_collection.update_one(
        {"email": current_user["email"]},
        {"$set": update.dict()}
    )
    return {
        "status": "success",
        "message": "User profile updated successfully"
    }


@router.put("/users/preferences")
def update_user_preferences(preferences: PreferencesModel, current_user=Depends(get_current_user)):
    users_collection.update_one(
        {"email": current_user["email"]},
        {"$set": {"favorite_categories": preferences.favorite_categories}}
    )
    return {
        "status": "success",
        "message": "User preferences updated successfully"
    }
