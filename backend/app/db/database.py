import asyncpg
from fastapi import FastAPI
from typing import Optional
from contextlib import asynccontextmanager

DB_URL = "postgresql://postgres:postgres@db:5432/books_db"

pool: Optional[asyncpg.pool.Pool] = None

async def connect_to_db():
    global pool
    pool = await asyncpg.create_pool(dsn=DB_URL)
    print("Connected to PostgreSQL")

async def close_db_connection():
    global pool
    if pool:
        await pool.close()
        print("Disconnected from PostgreSQL")

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_db()
    yield
    await close_db_connection()
