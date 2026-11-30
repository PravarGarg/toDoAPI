import os
import sqlite3
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Todo API")
DB_FILE = os.environ.get("TODO_DB", "todos.db")


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


class TodoCreate(BaseModel):
    title: str
    done: bool = False


def row_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "done": bool(row["done"]),
        "created_at": row["created_at"],
    }


@app.get("/")
def home():
    return {"message": "Todo API is running"}


@app.post("/todos", status_code=201)
def create_todo(todo: TodoCreate):
    created_at = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO todos (title, done, created_at) VALUES (?, ?, ?)",
        (todo.title, int(todo.done), created_at),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "title": todo.title, "done": todo.done, "created_at": created_at}


@app.get("/todos")
def list_todos(done: Optional[bool] = None):
    conn = get_connection()
    if done is None:
        rows = conn.execute("SELECT * FROM todos ORDER BY id").fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM todos WHERE done = ? ORDER BY id", (int(done),)
        ).fetchall()
    conn.close()
    return [row_to_dict(r) for r in rows]


@app.get("/todos/{todo_id}")
def get_todo(todo_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return row_to_dict(row)


@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoCreate):
    conn = get_connection()
    cur = conn.execute(
        "UPDATE todos SET title = ?, done = ? WHERE id = ?",
        (todo.title, int(todo.done), todo_id),
    )
    conn.commit()
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Todo not found")
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    conn.close()
    return row_to_dict(row)


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    conn = get_connection()
    cur = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"message": "Deleted"}