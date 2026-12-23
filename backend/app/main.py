"""A minimal two-tier API: FastAPI in front of PostgreSQL.

The database password comes only from the DB_PASSWORD environment variable.
Nothing secret is written in this file or anywhere else in the repo.
"""
import os
import time
from contextlib import asynccontextmanager

import psycopg
from psycopg.conninfo import make_conninfo
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


def conninfo() -> str:
    """Build the connection string from environment variables."""
    return make_conninfo(
        host=os.environ.get("DB_HOST", "db"),
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME", "app"),
        user=os.environ.get("DB_USER", "app"),
        password=os.environ["DB_PASSWORD"],  # fails loudly if it's missing
    )


def wait_for_db(attempts: int = 30) -> None:
    """The database may start after the API, so retry for up to a minute."""
    for i in range(attempts):
        try:
            with psycopg.connect(conninfo(), connect_timeout=2) as conn:
                conn.execute(
                    "CREATE TABLE IF NOT EXISTS items ("
                    " id SERIAL PRIMARY KEY,"
                    " name TEXT NOT NULL)"
                )
            return
        except psycopg.OperationalError:
            time.sleep(2)
    raise RuntimeError("database not reachable")


@asynccontextmanager
async def lifespan(app: FastAPI):
    wait_for_db()  # runs once at startup
    yield


app = FastAPI(title="fyp-api", lifespan=lifespan)


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)


@app.get("/health")
def health():
    """Is the process up? Doesn't touch the database (Kubernetes liveness probe)."""
    return {"status": "ok"}


@app.get("/ready")
def ready():
    """Can we reach the database? (Kubernetes readiness probe.)"""
    try:
        with psycopg.connect(conninfo(), connect_timeout=2) as conn:
            conn.execute("SELECT 1")
        return {"status": "ready"}
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail="database unavailable")


@app.get("/items")
def list_items():
    with psycopg.connect(conninfo()) as conn:
        rows = conn.execute("SELECT id, name FROM items ORDER BY id").fetchall()
    return [{"id": r[0], "name": r[1]} for r in rows]


@app.post("/items", status_code=201)
def create_item(item: ItemIn):
    with psycopg.connect(conninfo()) as conn:
        row = conn.execute(
            "INSERT INTO items (name) VALUES (%s) RETURNING id",  # %s: psycopg fills it safely
            (item.name,),
        ).fetchone()
    return {"id": row[0], "name": item.name}
