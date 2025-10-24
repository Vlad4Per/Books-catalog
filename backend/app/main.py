from fastapi import FastAPI


from app.api.v1.books import router as books_router
from app.db.database import lifespan

app = FastAPI(title="Books API", lifespan=lifespan)

@app.get("/api/ping")
async def health_check():
    return {"status": "OK"}

app.include_router(books_router, prefix="/api/v1/books")
