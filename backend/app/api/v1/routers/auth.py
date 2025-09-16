from fastapi import APIRouter, HTTPException, Depends
from app.schemas.user_schema import UserCreate, UserPublic
from app.core.security import get_password_hash, verify_password, create_access_token
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import os
from datetime import datetime

router = APIRouter()

# This is a placeholder for a proper database dependency injection
def get_db():
    # In a real app, this would come from a config file
    uri = os.getenv("DATABASE_URL", "mongodb://localhost:27017/")
    client = MongoClient(uri, server_api=ServerApi('1'))
    try:
        yield client.get_database("interview_feedback")
    finally:
        client.close()

@router.post("/register", response_model=UserPublic)
def register(user: UserCreate, db = Depends(get_db)):
    user_dict = user.dict()
    user_dict["hashed_password"] = get_password_hash(user.password)
    del user_dict["password"]
    
    # Check if user already exists
    if db.users.find_one({"email": user_dict["email"]}):
        raise HTTPException(status_code=400, detail="A user with this email already exists.")

    user_dict["createdAt"] = datetime.utcnow()
    result = db.users.insert_one(user_dict)
    
    created_user = db.users.find_one({"_id": result.inserted_id})
    
    # Convert ObjectId to string for the response model
    created_user["id"] = str(created_user["_id"])

    return created_user

@router.post("/login")
def login(user: UserCreate, db = Depends(get_db)):
    db_user = db.users.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}