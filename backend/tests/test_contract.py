"""Contract-тест: специфікація docs/api/openapi.yaml відповідає живому API."""

import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

from pathlib import Path

import pytest
import yaml
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from jsonschema import Draft7Validator

from app.db import Base, engine
from app.main import app

SPEC_PATH = Path(__file__).resolve().parents[2] / "docs" / "api" / "openapi.yaml"
SPEC = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


def spec_operations():
    for path, item in SPEC["paths"].items():
        for method in ("get", "post", "patch", "delete"):
            if method in item:
                yield path, method


def app_operations():
    for route in app.routes:
        if isinstance(route, APIRoute) and route.path.startswith("/api"):
            for method in route.methods:
                yield route.path, method.lower()


def check(response, path, method):
    """Перевіряє код і тіло відповіді на відповідність специфікації."""
    responses = SPEC["paths"][path][method]["responses"]
    code = str(response.status_code)
    assert code in responses, f"{method.upper()} {path}: код {code} не описано в контракті"
    resp = responses[code]
    if "$ref" in resp:
        resp = SPEC["components"]["responses"][resp["$ref"].split("/")[-1]]
    if "content" not in resp:
        return
    schema = dict(resp["content"]["application/json"]["schema"])
    schema["components"] = SPEC["components"]
    errors = list(Draft7Validator(schema).iter_errors(response.json()))
    assert not errors, f"{method.upper()} {path} {code}: {errors[0].message}"


def test_every_documented_operation_exists_in_code():
    assert set(spec_operations()) <= set(app_operations())


def test_every_api_operation_is_documented():
    assert set(app_operations()) <= set(spec_operations())


def test_version_matches_code():
    assert SPEC["info"]["version"] == "1.1.1"


def test_responses_match_contract(client):
    check(client.get("/api/health"), "/api/health", "get")
    check(client.get("/api/info"), "/api/info", "get")
    created = client.post("/api/tasks", json={"title": "Контракт"})
    check(created, "/api/tasks", "post")
    check(client.post("/api/tasks", json={"title": ""}), "/api/tasks", "post")
    check(client.get("/api/tasks"), "/api/tasks", "get")
    check(client.get("/api/tasks/stats"), "/api/tasks/stats", "get")
    task_id = created.json()["id"]
    check(client.patch(f"/api/tasks/{task_id}", json={"done": True}), "/api/tasks/{task_id}", "patch")
    check(client.patch("/api/tasks/999", json={"done": True}), "/api/tasks/{task_id}", "patch")
    check(client.delete("/api/tasks/999"), "/api/tasks/{task_id}", "delete")
    check(client.delete(f"/api/tasks/{task_id}"), "/api/tasks/{task_id}", "delete")


def test_db_outage_matches_contract(client, monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app import db

    unreachable = create_engine("postgresql+psycopg://a:a@127.0.0.1:1/a")
    monkeypatch.setattr(db, "SessionLocal", sessionmaker(bind=unreachable))
    with TestClient(app, raise_server_exceptions=False) as c:
        check(c.get("/api/health"), "/api/health", "get")
        check(c.get("/api/tasks"), "/api/tasks", "get")
