from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)
    role: str = Field(default="guest")


class LoginRequest(BaseModel):
    username: str
    password: str


class ResourceCreate(BaseModel):
    title: str
    description: str = ""
