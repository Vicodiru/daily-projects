"""URL shortener: FastAPI + SQLite."""
import secrets
import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import AnyHttpUrl, BaseModel

app = FastAPI(title="URL Shortener")
db = sqlite3.connect("urls.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS urls (code TEXT PRIMARY KEY, target TEXT NOT NULL, hits INTEGER DEFAULT 0)")


class ShortenIn(BaseModel):
    url: AnyHttpUrl


@app.post("/shorten", status_code=201)
def shorten(body: ShortenIn):
    code = secrets.token_urlsafe(5)
    db.execute("INSERT INTO urls (code, target) VALUES (?, ?)", (code, str(body.url)))
    db.commit()
    return {"code": code, "short_path": f"/{code}"}


@app.get("/{code}")
def go(code: str):
    row = db.execute("SELECT target FROM urls WHERE code=?", (code,)).fetchone()
    if not row:
        raise HTTPException(404, "Unknown code")
    db.execute("UPDATE urls SET hits = hits + 1 WHERE code=?", (code,))
    db.commit()
    return RedirectResponse(row[0])


@app.get("/stats/{code}")
def stats(code: str):
    row = db.execute("SELECT target, hits FROM urls WHERE code=?", (code,)).fetchone()
    if not row:
        raise HTTPException(404, "Unknown code")
    return {"target": row[0], "hits": row[1]}
