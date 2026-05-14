from fastapi import FastAPI
from pydantic import BaseModel

from database import create_table, get_db_connection

app = FastAPI(title="Task 8.1")


class User(BaseModel):
    username: str
    password: str


@app.on_event("startup")
def startup():
    create_table()


@app.post("/register")
def register(user: User):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (user.username, user.password),
    )
    connection.commit()
    connection.close()

    return {"message": "User registered successfully!"}
