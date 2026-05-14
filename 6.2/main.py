from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from passlib.context import CryptContext
import secrets

from models import User, UserInDB

app = FastAPI(title="Task 6.2")
security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

fake_users_db: dict[str, UserInDB] = {}


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def find_user(username: str) -> UserInDB | None:
    for saved_username, user in fake_users_db.items():
        if secrets.compare_digest(saved_username, username):
            return user
    return None


def auth_user(credentials: HTTPBasicCredentials = Depends(security)) -> UserInDB:
    user = find_user(credentials.username)

    if user is None or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )

    return user


@app.post("/register")
def register(user: User):
    if find_user(user.username) is not None:
        raise HTTPException(status_code=409, detail="User already exists")

    user_in_db = UserInDB(
        username=user.username,
        hashed_password=get_password_hash(user.password),
    )
    fake_users_db[user.username] = user_in_db
    return {"message": "User registered successfully"}


@app.get("/login")
def login(user: UserInDB = Depends(auth_user)):
    return {"message": f"Welcome, {user.username}!"}
