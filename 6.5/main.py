from datetime import datetime, timedelta, timezone
import secrets
import time

import jwt
from fastapi import FastAPI, Header, HTTPException, Request, status
from passlib.context import CryptContext

from models import User

app = FastAPI(title="Task 6.5")

SECRET_KEY = "secret-key-for-task-6-5"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
fake_users_db: dict[str, str] = {}
request_log: dict[str, list[float]] = {}


def check_rate_limit(request: Request, action: str, limit: int, seconds: int = 60):
    client_host = request.client.host if request.client else "unknown"
    key = f"{client_host}:{action}"
    now = time.time()

    timestamps = [item for item in request_log.get(key, []) if now - item < seconds]

    if len(timestamps) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests",
        )

    timestamps.append(now)
    request_log[key] = timestamps


def find_username(username: str) -> str | None:
    for saved_username in fake_users_db:
        if secrets.compare_digest(saved_username, username):
            return saved_username
    return None


def create_access_token(username: str) -> str:
    payload = {
        "sub": username,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(authorization: str | None) -> str:
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")

    token = authorization.removeprefix("Bearer ").strip()

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = payload.get("sub")
    if username is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    return username


@app.post("/register", status_code=201)
def register(user: User, request: Request):
    check_rate_limit(request, "register", limit=1)

    if find_username(user.username) is not None:
        raise HTTPException(status_code=409, detail="User already exists")

    fake_users_db[user.username] = pwd_context.hash(user.password)
    return {"message": "New user created"}


@app.post("/login")
def login(user: User, request: Request):
    check_rate_limit(request, "login", limit=5)

    saved_username = find_username(user.username)
    if saved_username is None:
        raise HTTPException(status_code=404, detail="User not found")

    hashed_password = fake_users_db[saved_username]
    if not pwd_context.verify(user.password, hashed_password):
        raise HTTPException(status_code=401, detail="Authorization failed")

    token = create_access_token(saved_username)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/protected_resource")
def protected_resource(authorization: str | None = Header(default=None)):
    username = get_current_user(authorization)
    return {"message": "Access granted", "user": username}
