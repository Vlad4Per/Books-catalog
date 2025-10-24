from fastapi import APIRouter, Query, HTTPException
from typing import Optional
from uuid import UUID
import app.db.database as db
from app.schemas.book import BookOut, BookCreate, BookUpdate, SortField, Order

router = APIRouter()


@router.get("", response_model=dict)
async def get_books(
        page: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=100),
        sort: Optional[SortField] = SortField.title,
        order: Optional[Order] = Order.asc,
        title: Optional[str] = None,
        genre_id: Optional[UUID] = None,
        contributor_id: Optional[UUID] = None,
        published_year: Optional[int] = None,
        rating_min: Optional[float] = Query(None, ge=0.0, le=10.0),
        rating_max: Optional[float] = Query(None, ge=0.0, le=10.0)
):
    """Get a paginated list of books with optional filtering and sorting.

        Args:
            page (int): Page number for pagination (default 1).
            page_size (int): Number of items per page (default 10, max 100).
            sort (Optional[SortField]): Field to sort by: 'title', 'rating', 'published_year'.
            order (Optional[Order]): Sort order: 'asc' or 'desc'.
            title (Optional[str]): Filter by book title (case-insensitive partial match).
            genre_id (Optional[UUID]): Filter by genre ID.
            contributor_id (Optional[UUID]): Filter by contributor ID.
            published_year (Optional[int]): Filter by published year.
            rating_min (Optional[float]): Minimum rating filter.
            rating_max (Optional[float]): Maximum rating filter.

        Returns:
            dict: Contains 'items' (list of books), 'total' (total count),
                'page', and 'page_size'.

        Raises:
          HTTPException: 500 if database connection is not available or query fails.
    """
    if not db.pool:
        raise HTTPException(status_code=500, detail="Database not connected")

    filters = []
    params = []

    if title:
        filters.append(f"b.title ILIKE ${len(params) + 1}")
        params.append(f"%{title}%")
    if published_year:
        filters.append(f"b.published_year = ${len(params) + 1}")
        params.append(published_year)
    if rating_min is not None:
        filters.append(f"b.rating >= ${len(params) + 1}")
        params.append(rating_min)
    if rating_max is not None:
        filters.append(f"b.rating <= ${len(params) + 1}")
        params.append(rating_max)
    if genre_id:
        filters.append(f"bg.genre_id = ${len(params) + 1}")
        params.append(genre_id)
    if contributor_id:
        filters.append(f"bc.contributor_id = ${len(params) + 1}")
        params.append(contributor_id)

    where_clause = f"WHERE {' AND '.join(filters)}" if filters else ""
    offset = (page - 1) * page_size

    query = f"""
        SELECT b.id, b.title, b.rating, b.description, b.published_year,
               ARRAY_AGG(DISTINCT g.name) AS genres,
               ARRAY_AGG(DISTINCT c.full_name) AS contributors
        FROM book b
        LEFT JOIN book_genre bg ON b.id = bg.book_id
        LEFT JOIN genre g ON bg.genre_id = g.id
        LEFT JOIN book_contributor bc ON b.id = bc.book_id
        LEFT JOIN contributor c ON bc.contributor_id = c.id
        {where_clause}
        GROUP BY b.id, b.title, b.rating, b.description, b.published_year
        ORDER BY {sort.value} {order.value}
        LIMIT {page_size} OFFSET {offset}
    """

    total_query = f"""
        SELECT COUNT(DISTINCT b.id)
        FROM book b
        {where_clause}
    """

    async with db.pool.acquire() as conn:
        try:
            rows = await conn.fetch(query, *params)
            total = await conn.fetchval(total_query, *params)
            items = [
                {
                    "id": r["id"],
                    "title": r["title"],
                    "rating": r["rating"],
                    "description": r["description"],
                    "published_year": r["published_year"],
                    "genres": [g for g in r["genres"] if g],
                    "contributors": [c for c in r["contributors"] if c],
                }
                for r in rows
            ]

            return {"items": items, "total": total, "page": page, "page_size": page_size}
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


@router.post("", response_model=BookOut)
async def create_book(book: BookCreate):
    """Create a new book in the database.

    Args:
        book (BookCreate): Book creation model containing title, rating,
                           description, published_year, optional genre_ids
                           and contributors.

    Returns:
        BookOut: Created book with generated ID, genres, and contributors.

    Raises:
        HTTPException: 400 if insertion fails.
        HTTPException: 500 if database is not connected.
    """
    if not db.pool:
        raise HTTPException(status_code=500, detail="Database not connected")
    async with db.pool.acquire() as conn:
        async with conn.transaction():
            try:
                row = await conn.fetchrow(
                    """
                    INSERT INTO book (title, rating, description, published_year)
                    VALUES ($1, $2, $3, $4)
                    RETURNING id, title, rating, description, published_year
                    """,
                    book.title, book.rating, book.description, book.published_year
                )
                book_id = row["id"]

                if book.genre_ids:
                    await conn.executemany(
                        "INSERT INTO book_genre (book_id, genre_id) VALUES ($1, $2)",
                        [(book_id, g) for g in book.genre_ids]
                    )

                if book.contributors:
                    await conn.executemany(
                        "INSERT INTO book_contributor (book_id, contributor_id, role) VALUES ($1, $2, $3)",
                        [(book_id, c.contributor_id, c.role) for c in book.contributors]
                    )

                genres = [
                    r["name"] for r in await conn.fetch(
                        """
                        SELECT g.name 
                        FROM genre g 
                        JOIN book_genre bg ON g.id = bg.genre_id 
                        WHERE bg.book_id = $1
                        """,
                        book_id
                    )
                ]
                contributors = [
                    dict(r) for r in await conn.fetch(
                        """
                        SELECT c.full_name AS contributor_name, bc.role 
                        FROM book_contributor bc 
                        JOIN contributor c ON bc.contributor_id = c.id 
                        WHERE bc.book_id = $1
                        """,
                        book_id
                    )
                ]

                return BookOut(
                    id=book_id,
                    title=row["title"],
                    rating=row["rating"],
                    description=row["description"],
                    published_year=row["published_year"],
                    genres=genres,
                    contributors=contributors
                )

            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))


@router.patch("/{book_id}", response_model=BookOut)
async def update_book(book_id: UUID, book: BookUpdate):
    """Update an existing book's information.

        Args:
            book_id (UUID): ID of the book to update.
            book (BookUpdate): Model containing fields to update.

        Returns:
            BookOut: Updated book with current genres and contributors.

        Raises:
            HTTPException: 400 if update fails.
            HTTPException: 500 if database is not connected.
    """
    if not db.pool:
        raise HTTPException(status_code=500, detail="Database not connected")

    data = book.model_dump(exclude_unset=True)
    fields, values = [], []

    for f in ["title", "rating", "description", "published_year"]:
        if f in data:
            fields.append(f"{f} = ${len(values) + 1}")
            values.append(data[f])

    async with db.pool.acquire() as conn:
        async with conn.transaction():
            try:
                if fields:
                    query = f"UPDATE book SET {', '.join(fields)}, updated_at = now() WHERE id = ${len(values) + 1}"
                    values.append(book_id)
                    await conn.execute(query, *values)

                if "genre_ids" in data:
                    await conn.execute("DELETE FROM book_genre WHERE book_id = $1", book_id)
                    await conn.executemany(
                        "INSERT INTO book_genre (book_id, genre_id) VALUES ($1, $2)",
                        [(book_id, g) for g in data["genre_ids"]]
                    )

                if "contributors" in data:
                    await conn.execute("DELETE FROM book_contributor WHERE book_id = $1", book_id)
                    await conn.executemany(
                        "INSERT INTO book_contributor (book_id, contributor_id, role) VALUES ($1, $2, $3)",
                        [(book_id, c["contributor_id"], c["role"]) for c in data["contributors"]]
                    )

                book_row = await conn.fetchrow("SELECT * FROM book WHERE id = $1", book_id)
                genres = [
                    r["name"] for r in await conn.fetch(
                        """
                        SELECT g.name 
                        FROM genre g 
                        JOIN book_genre bg ON g.id = bg.genre_id 
                        WHERE bg.book_id = $1
                        """,
                        book_id
                    )
                ]
                contributors = [
                    dict(r) for r in await conn.fetch(
                        """
                        SELECT c.full_name AS contributor_name, bc.role 
                        FROM book_contributor bc 
                        JOIN contributor c ON bc.contributor_id = c.id 
                        WHERE bc.book_id = $1
                        """,
                        book_id
                    )
                ]

                return BookOut(
                    id=book_row["id"],
                    title=book_row["title"],
                    rating=book_row["rating"],
                    description=book_row["description"],
                    published_year=book_row["published_year"],
                    genres=genres,
                    contributors=contributors
                )

            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{book_id}")
async def delete_book(book_id: UUID):
    """Delete a book from the database.

        Args:
            book_id (UUID): ID of the book to delete.

        Returns:
            dict: Status of deletion and deleted book ID.

        Raises:
            HTTPException: 404 if book not found.
            HTTPException: 500 if database is not connected.
    """
    if not db.pool:
        raise HTTPException(status_code=500, detail="Database not connected")

    async with db.pool.acquire() as conn:
        async with conn.transaction():
            book = await conn.fetchrow("SELECT id FROM book WHERE id = $1", book_id)
            if not book:
                raise HTTPException(status_code=404, detail="Book not found")

            await conn.execute("DELETE FROM book WHERE id = $1", book_id)
            return {"status": "deleted", "book_id": str(book_id)}
