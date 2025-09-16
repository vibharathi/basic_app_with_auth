from fastapi import APIRouter, HTTPException, Depends
from app.core.security import get_password_hash
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
import os
import uuid
from datetime import datetime, timedelta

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

@router.post("/forgot-password")
def forgot_password(email_data: dict, db = Depends(get_db)):
    email = email_data.get("email")
    user = db.users.find_one({"email": email})
    if not user:
        # Still return a success message to prevent user enumeration
        return {"message": "If an account with that email exists, a password reset link has been sent."}

    reset_token = str(uuid.uuid4())
    reset_token_expires = datetime.utcnow() + timedelta(hours=1)

    db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"reset_token": reset_token, "reset_token_expires": reset_token_expires}}
    )

    # In a real app, you would send an email here.
    # For now, we'll just print the token to the console.
    print(f"Password reset token for {email}: {reset_token}")

    return {"message": "If an account with that email exists, a password reset link has been sent."}

@router.post("/reset-password")
def reset_password(reset_data: dict, db = Depends(get_db)):
    token = reset_data.get("token")
    new_password = reset_data.get("password")

    user = db.users.find_one({
        "reset_token": token,
        "reset_token_expires": {"$gt": datetime.utcnow()}
    })

    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired password reset token.")

    hashed_password = get_password_hash(new_password)
    db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {
            "hashed_password": hashed_password,
            "reset_token": None,
            "reset_token_expires": None
        }}
    )

    return {"message": "Password has been reset successfully."}