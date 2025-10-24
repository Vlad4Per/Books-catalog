import pytest
import httpx

@pytest.mark.anyio
async def test_books_crud_real_server():
    async with httpx.AsyncClient() as client:

        # CREATE
        book = {
            "title": "Test Book",
            "rating": 4.5,
            "description": "A test book",
            "published_year": 2023,
        }
        response = await client.post("http://localhost:8000/api/v1/books", json=book)
        assert response.status_code == 200
        created_book = response.json()
        book_id = created_book["id"]


        assert created_book["title"] == book["title"]
        assert created_book["rating"] == book["rating"]
        assert created_book["description"] == book["description"]
        assert created_book["published_year"] == book["published_year"]
        assert created_book["genres"] == []
        assert created_book["contributors"] == []

        # READ
        response = await client.get("http://localhost:8000/api/v1/books")
        assert response.status_code == 200
        data = response.json()
        assert any(item["id"] == book_id for item in data["items"])

        # UPDATE
        update_book_fields = {"title": "Updated Test Book", "rating": 5.0}
        response = await client.patch(f"http://localhost:8000/api/v1/books/{book_id}", json=update_book_fields)
        assert response.status_code == 200
        updated_book = response.json()
        assert updated_book["title"] == update_book_fields["title"]
        assert updated_book["rating"] == update_book_fields["rating"]

        # DELETE
        response = await client.delete(f"http://localhost:8000/api/v1/books/{book_id}")
        assert response.status_code == 200
        result = response.json()
        assert result["status"] == "deleted"
        assert result["book_id"] == book_id

        response = await client.get("http://localhost:8000/api/v1/books")
        data = response.json()
        assert all(item["id"] != book_id for item in data["items"])
