import os

# Тести працюють з окремою SQLite-базою, а не з PostgreSQL
os.environ["DATABASE_URL"] = "sqlite:///./test.db"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_info(client):
    r = client.get("/api/info")
    assert r.status_code == 200
    assert set(r.json()) == {"version", "env", "log_level", "pod"}


def test_create_and_list(client):
    r = client.post("/api/tasks", json={"title": "Write Dockerfile"})
    assert r.status_code == 201
    assert r.json()["title"] == "Write Dockerfile"
    assert r.json()["done"] is False

    r = client.get("/api/tasks")
    assert len(r.json()) == 1


def test_empty_title_rejected(client):
    r = client.post("/api/tasks", json={"title": ""})
    assert r.status_code == 422


def test_mark_done(client):
    task_id = client.post("/api/tasks", json={"title": "Test"}).json()["id"]
    r = client.patch(f"/api/tasks/{task_id}", json={"done": True})
    assert r.status_code == 200
    assert r.json()["done"] is True


def test_delete(client):
    task_id = client.post("/api/tasks", json={"title": "Delete me"}).json()["id"]
    assert client.delete(f"/api/tasks/{task_id}").status_code == 204
    assert client.get("/api/tasks").json() == []


def test_not_found(client):
    assert client.patch("/api/tasks/999", json={"done": True}).status_code == 404
    assert client.delete("/api/tasks/999").status_code == 404


def test_stats(client):
    client.post("/api/tasks", json={"title": "a"})
    r = client.post("/api/tasks", json={"title": "b"})
    client.patch(f"/api/tasks/{r.json()['id']}", json={"done": True})
    assert client.get("/api/tasks/stats").json() == {"total": 2, "done": 1, "open": 1}


# --- Відтворення інциденту INC-001: БД стає недоступною після старту API ---


@pytest.fixture()
def db_down(client, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app import db

    unreachable = create_engine("postgresql+psycopg://app:app@127.0.0.1:1/tasks")
    monkeypatch.setattr(db, "SessionLocal", sessionmaker(bind=unreachable))
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


def test_health_reports_db_outage(db_down):
    assert db_down.get("/api/health").status_code == 503


def test_db_outage_returns_json_error(db_down):
    r = db_down.get("/api/tasks")
    assert r.status_code == 503
    assert r.json() == {"detail": "Database unavailable"}
