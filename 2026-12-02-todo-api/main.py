"""A small REST API with FastAPI + SQLite."""
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Todo API")
db = sqlite3.connect("todos.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS todos (id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER DEFAULT 0)")


class TodoIn(BaseModel):
    title: str
    done: bool = False


@app.post("/todos", status_code=201)
def create(todo: TodoIn):
    cur = db.execute("INSERT INTO todos (title, done) VALUES (?, ?)", (todo.title, int(todo.done)))
    db.commit()
    return {"id": cur.lastrowid, **todo.model_dump()}


@app.get("/todos")
def list_todos():
    return [{"id": i, "title": t, "done": bool(d)} for i, t, d in db.execute("SELECT * FROM todos")]


@app.put("/todos/{todo_id}")
def update(todo_id: int, todo: TodoIn):
    cur = db.execute("UPDATE todos SET title=?, done=? WHERE id=?", (todo.title, int(todo.done), todo_id))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Todo not found")
    return {"id": todo_id, **todo.model_dump()}


@app.delete("/todos/{todo_id}", status_code=204)
def delete(todo_id: int):
    cur = db.execute("DELETE FROM todos WHERE id=?", (todo_id,))
    db.commit()
    if cur.rowcount == 0:
        raise HTTPException(404, "Todo not found")
