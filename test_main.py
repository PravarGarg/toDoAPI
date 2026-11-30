import os
import tempfile

os.environ["TODO_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)


def test_home():
    assert client.get("/").status_code == 200


def test_create_and_get():
    r = client.post("/todos", json={"title": "Learn FastAPI"})
    assert r.status_code == 201
    todo = r.json()
    assert todo["title"] == "Learn FastAPI"
    assert todo["done"] is False
    assert "created_at" in todo

    r = client.get(f"/todos/{todo['id']}")
    assert r.status_code == 200
    assert r.json()["title"] == "Learn FastAPI"


def test_update():
    todo = client.post("/todos", json={"title": "Old"}).json()
    r = client.put(f"/todos/{todo['id']}", json={"title": "New", "done": True})
    assert r.status_code == 200
    assert r.json()["title"] == "New"
    assert r.json()["done"] is True


def test_filter_by_done():
    client.post("/todos", json={"title": "finished", "done": True})
    client.post("/todos", json={"title": "pending", "done": False})
    done = client.get("/todos?done=true").json()
    assert done and all(t["done"] for t in done)
    pending = client.get("/todos?done=false").json()
    assert pending and all(not t["done"] for t in pending)


def test_delete_and_404():
    todo = client.post("/todos", json={"title": "temp"}).json()
    assert client.delete(f"/todos/{todo['id']}").status_code == 200
    assert client.get(f"/todos/{todo['id']}").status_code == 404
    assert client.delete(f"/todos/{todo['id']}").status_code == 404


def test_validation():
    assert client.post("/todos", json={}).status_code == 422