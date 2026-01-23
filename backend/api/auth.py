from fastapi import APIRouter, HTTPException, Body
from argon2 import PasswordHasher
from pymongo import MongoClient
from backend.core.user_models import UserRegister, UserLogin
import os

router = APIRouter()
ph = PasswordHasher()

# Database setup (Lazy connection or reuse main, for now creating new instance for separation concerns or reuse utils if strictly needed, but let's keep it simple)
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/morpion_pro")
client = MongoClient(MONGO_URI)
db = client["morpion_pro"]
users_collection = db.users

@router.post("/register")
def register(user: UserRegister):
    if users_collection.find_one({"username": user.username}):
        raise HTTPException(status_code=400, detail="Username already exists")
    
    hash = ph.hash(user.password)
    users_collection.insert_one({"username": user.username, "password_hash": hash})
    return {"message": "User created successfully"}

@router.post("/login")
def login(user: UserLogin):
    user_db = users_collection.find_one({"username": user.username})
    if not user_db:
        raise HTTPException(status_code=400, detail="Invalid username or password")
    
    try:
        ph.verify(user_db["password_hash"], user.password)
    except:
        raise HTTPException(status_code=400, detail="Invalid username or password")
        
    return {"message": "Login successful", "username": user.username}
