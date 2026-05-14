from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

from database import create_table, get_db_connection

app = FastAPI(title="Task 8.2")


class TodoCreate(BaseModel):
    title: str
    description: str


class TodoUpdate(BaseModel):
    title: str
    description: str
    completed: bool


def row_to_todo(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


@app.on_event("startup")
def startup():
    create_table()


@app.post("/todos", status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
        (todo.title, todo.description, 0),
    )
    connection.commit()

    todo_id = cursor.lastrowid
    row = cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    connection.close()
    return row_to_todo(row)


@app.get("/todos/{todo_id}")
def get_todo(todo_id: int):
    connection = get_db_connection()
    row = connection.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")

    return row_to_todo(row)


@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoUpdate):
    connection = get_db_connection()
    cursor = connection.cursor()

    row = cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        connection.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    cursor.execute(
        """
        UPDATE todos
        SET title = ?, description = ?, completed = ?
        WHERE id = ?
        """,
        (todo.title, todo.description, int(todo.completed), todo_id),
    )
    connection.commit()

    updated_row = cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    connection.close()
    return row_to_todo(updated_row)


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    connection = get_db_connection()
    cursor = connection.cursor()

    row = cursor.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if row is None:
        connection.close()
        raise HTTPException(status_code=404, detail="Todo not found")

    cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    connection.commit()
    connection.close()

    return {"message": "Todo deleted successfully"}
