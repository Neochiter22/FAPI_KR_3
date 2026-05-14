from datetime import datetime, timedelta, timezone
import secrets

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, status
from passlib.context import CryptContext

from models import LoginRequest, RegisterRequest, ResourceCreate

app = FastAPI(title="Task 7.1")

SECRET_KEY = "secret-key-for-task-7-1"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

roles_permissions = {
    "admin": {"create", "read", "update", "delete"},
    "user": {"read", "update"},
    "guest": {"read_public"},
}

fake_users_db: dict[str, dict] = {}
resources: dict[int, dict] = {}
next_resource_id = 1


def find_user(username: str) -> dict | None:
    for saved_username, user in fake_users_db.items():
        if secrets.compare_digest(saved_username, username):
            return user
    return None


def create_access_token(username: str, role: str) -> str:
    payload = {
        "sub": username,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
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
    user = find_user(username) if username else None

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user


def require_permission(permission: str):
    def checker(user: dict = Depends(get_current_user)) -> dict:
        role = user["role"]
        if permission not in roles_permissions.get(role, set()):
            raise HTTPException(status_code=403, detail="Forbidden")
        return user

    return checker


@app.post("/register", status_code=201)
def register(data: RegisterRequest):
    if data.role not in roles_permissions:
        raise HTTPException(status_code=400, detail="Invalid role")

    if find_user(data.username) is not None:
        raise HTTPException(status_code=409, detail="User already exists")

    fake_users_db[data.username] = {
        "username": data.username,
        "hashed_password": pwd_context.hash(data.password),
        "role": data.role,
    }
    return {"message": "User registered", "role": data.role}


@app.post("/login")
def login(data: LoginRequest):
    user = find_user(data.username)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if not pwd_context.verify(data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Authorization failed")

    token = create_access_token(user["username"], user["role"])
    return {"access_token": token, "token_type": "bearer"}


@app.get("/protected_resource")
def protected_resource(user: dict = Depends(require_permission("read"))):
    return {"message": "Access granted", "role": user["role"]}


@app.get("/public_resource")
def public_resource(user: dict = Depends(require_permission("read_public"))):
    return {"message": "Guest access granted", "role": user["role"]}


@app.post("/resources")
def create_resource(data: ResourceCreate, user: dict = Depends(require_permission("create"))):
    global next_resource_id

    resource = {
        "id": next_resource_id,
        "title": data.title,
        "description": data.description,
        "owner": user["username"],
    }
    resources[next_resource_id] = resource
    next_resource_id += 1
    return resource


@app.get("/resources/{resource_id}")
def read_resource(resource_id: int, user: dict = Depends(require_permission("read"))):
    resource = resources.get(resource_id)
    if resource is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    return resource


@app.put("/resources/{resource_id}")
def update_resource(
    resource_id: int,
    data: ResourceCreate,
    user: dict = Depends(require_permission("update")),
):
    resource = resources.get(resource_id)
    if resource is None:
        raise HTTPException(status_code=404, detail="Resource not found")

    resource["title"] = data.title
    resource["description"] = data.description
    return resource


@app.delete("/resources/{resource_id}")
def delete_resource(resource_id: int, user: dict = Depends(require_permission("delete"))):
    if resource_id not in resources:
        raise HTTPException(status_code=404, detail="Resource not found")

    del resources[resource_id]
    return {"message": "Resource deleted"}
