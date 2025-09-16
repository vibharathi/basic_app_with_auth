from fastapi import APIRouter, Depends
from app.schemas.user_schema import UserPublic
from app.api.v1.dependencies import get_current_user

router = APIRouter()

@router.get("/me", response_model=UserPublic)
def read_users_me(current_user: dict = Depends(get_current_user)):
    # Convert ObjectId to string for the response model
    current_user["id"] = str(current_user["_id"])
    return current_user