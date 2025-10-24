# 📚 Books Catalog

Тестовое задание — сервис для работы с книгами.
Проект реализует все пункты 1–4 из задания, включая исправление функций, API, CRUD, фильтры, пагинацию и сортировку.

## ⚙️ Технологии

Python 3.10+

FastAPI — современный веб-фреймворк

PostgreSQL 14+

Pydantic — валидация данных

pytest — тестирование

Docker / docker-compose — окружение

## 🚀 Запуск проекта
1️⃣ Клонирование репозитория

`git clone git@github.com:Vlad4Per/Books-catalog.git`

`cd books-catalog`

2️⃣ Запуск через Docker

`docker-compose up --build`

Команда автоматически соберёт и запустит два контейнера:

🐘 PostgreSQL — база данных

⚡ FastAPI — веб-приложение (основное API)

После успешного запуска сервис будет доступен в браузере по адресу:

API: http://localhost:8000

Контейнеры работают в связке — FastAPI подключается к PostgreSQL внутри одной docker-сети.
Все инициализация базы выполняются автоматически при старте.

## 🧠 Архитектура проекта
<img width="377" height="695" alt="image" src="https://github.com/user-attachments/assets/416a95c4-0037-4467-95c9-602a3e1f5867" />

# 📘 Примеры использования API
## Health-check

`curl -X GET http://localhost:8000/api/ping`

Ответ:

`{"status": "ok"}`

## 📚 Получение списка книг

`curl -X GET "http://localhost:8000/api/v1/books?page=1&page_size=5&sort=rating&order=desc&q=ring"`

Ответ:

`{
  "items": [
    {
      "id": "uuid",
      "title": "The Lord of the Rings",
      "rating": 9.5,
      "description": "Epic fantasy novel",
      "published_year": 1954
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 5
}`

## ➕ Создание книги

`curl -X POST "http://localhost:8000/api/v1/books" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "New Book",
    "rating": 8.7,
    "description": "Test book",
    "published_year": 2021,
    "genre_ids": ["uuid-genre"],
    "contributors": [{"contributor_id": "uuid-person", "role": "author"}]
  }'`

## 📝 Обновление книги

`curl -X PATCH "http://localhost:8000/api/v1/books/<book_id>" \
  -H "Content-Type: application/json" \
  -d '{"rating": 9.9}'
`
## ❌ Удаление книги
`curl -X DELETE "http://localhost:8000/api/v1/books/<book_id>"`

# 🧪 Запуск тестов

## 🔬 Тестирование API

Чтобы запустить тесты внутри контейнера:

Откройте bash контейнера FastAPI:

`docker exec -it books_backend /bin/bash`

Внутри контейнера выполните команду pytest:

`pytest -v`

После этого вы увидите подробный вывод всех тестов, проверку CRUD API.

## 🔬 Тестирование функций первого задания

Чтобы запустить тесты для исправленных функций (первый пункт задания):

`docker-compose run --rm --entrypoint pytest task1 -v`


# 🚧 Future Improvements

Возможные доработки и улучшения проекта:

### Мокирование базы данных в тестах
Для повышения безопасности и независимости тестов можно использовать мок-объекты вместо реальной базы данных.  
Это позволит запускать тесты быстрее и без риска повредить реальные данные.

### Использование `.env` для дополнительных настроек
Можно добавить переменные окружения для конфигурации логирования, лимитов запросов, секретных ключей и других параметров.

### Расширение API
- Добавление эндпоинтов для работы с жанрами (`genre`) и авторами/редакторами (`contributors`) напрямую через API.  
- Возможность создавать, обновлять и удалять жанры и авторов.  
- Улучшение фильтров и сортировки по новым полям.

### Более разнообразные тесты
- Покрытие граничных случаев, ошибок валидации, больших объёмов данных.  
- Проверка сложных сценариев CRUD и M2M-связей.

### Дополнительные улучшения
- CI/CD с автоматическим запуском тестов.  
- Метрики и логирование запросов для анализа производительности.  
- Импорт данных из CSV/JSON с батчевой обработкой и UPSERT.
