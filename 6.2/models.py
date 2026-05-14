from pydantic import BaseModel, Field


class UserBase(BaseModel):
    username: str = Field(..., min_length=1)


class User(UserBase):
    password: str = Field(..., min_length=1)


class UserInDB(UserBase):
    hashed_password: str
