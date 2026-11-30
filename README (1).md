# Todo API

A beginner-friendly REST API built with FastAPI and SQLite.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs to try every endpoint in your browser.

## Endpoints

| Method | Path            | Description                          |
|--------|-----------------|--------------------------------------|
| GET    | /               | Health check                         |
| POST   | /todos          | Create a todo                        |
| GET    | /todos          | List todos (`?done=true` or `false`) |
| GET    | /todos/{id}     | Get one todo                         |
| PUT    | /todos/{id}     | Update a todo                        |
| DELETE | /todos/{id}     | Delete a todo                        |

## Test

```bash
pytest
```

## Ideas to extend

- Add a `due_date` field
- Add `PATCH /todos/{id}` to update only some fields
- Add user accounts with login
