from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from core.security import get_current_user
from schemas.user import UserUpdateModel, PreferencesModel
from db.mongodb import users_collection

router = APIRouter(tags=["users"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")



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
