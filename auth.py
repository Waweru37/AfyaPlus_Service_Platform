# auth.py - bcrypt hashing, JWT create/decode/expire, current_user dependency.
import os
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

load_dotenv()

SECRET = os.getenv("JWT_SECRET", "week6-capstone-dev-secret-change-in-production")

USERS = {
    "mercy": {"password_hash": bcrypt.hashpw(b"logistics2026", bcrypt.gensalt()).decode(),
              "role": "coordinator"},
    "guest": {"password_hash": bcrypt.hashpw(b"readonly2026", bcrypt.gensalt()).decode(),
              "role": "viewer"},
}

security = HTTPBearer()


def check_password(username: str, password: str) -> bool:
    user = USERS.get(username)
    if not user:
        return False
    return bcrypt.checkpw(password.encode(), user["password_hash"].encode())


def create_token(username: str) -> str:
    role = USERS[username]["role"]
    now = datetime.now(timezone.utc)
    payload = {"sub": username, "role": role, "iat": now, "exp": now + timedelta(minutes=30)}
    return jwt.encode(payload, SECRET, algorithm="HS256")


def current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    token = credentials.credentials
    try:
        return jwt.decode(token, SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token. Please log in again.")
