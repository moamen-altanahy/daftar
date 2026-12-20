"""The security axis, proven rather than asserted: a write without the token is refused, and a
write with it leaves an audit row naming the actor, the action, the IP and the request id."""
import os

os.environ.setdefault("ADMIN_TOKEN", "test-admin-token")
os.environ.setdefault("SQLITE_PATH", "/tmp/security-test.db")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

TOKEN = os.environ["ADMIN_TOKEN"]
AUTH = {"Authorization": f"Bearer {TOKEN}"}
ENTRY = {
    "entry_date": "2026-01-01",
    "memo": "security test entry",
    "lines": [{"account_code": "1000", "debit": 10}, {"account_code": "4000", "credit": 10}],
}


@pytest.fixture(scope="module")
def client():
    from app.db import Database, init_db
    from app.main import app

    init_db(Database())
    return TestClient(app)


def test_a_write_without_the_token_is_refused(client):
    r = client.post("/api/entries", json=ENTRY)
    assert r.status_code == 403, r.text
    assert r.json()["error"] == "forbidden"
    assert r.json()["request_id"], "a refusal must carry the request id that ties it to the log"


def test_a_write_with_a_wrong_token_is_refused(client):
    r = client.post("/api/entries", json=ENTRY, headers={"Authorization": "Bearer not-the-token"})
    assert r.status_code == 403


def test_the_audit_log_is_not_readable_without_the_token(client):
    assert client.get("/api/audit").status_code == 403


def test_a_write_with_the_token_leaves_an_audit_row(client):
    before = client.get("/api/audit?limit=100", headers=AUTH).json()["count"]
    r = client.post("/api/entries", json=ENTRY, headers=AUTH)
    assert r.status_code in (200, 201), r.text
    body = client.get("/api/audit?limit=100", headers=AUTH).json()
    assert body["count"] >= before + 1
    newest = body["rows"][0]
    assert newest["actor"] == "admin"
    assert newest["action"] == "post"
    assert newest["entity"] == "entries"
    assert newest["request_id"], "the row must carry the request id it was written under"
    assert "ip" in newest, "the row must record where the write came from"


def test_every_response_carries_a_content_security_policy(client):
    policy = client.get("/api/health").headers.get("content-security-policy", "")
    assert "default-src 'self'" in policy, policy
    assert "frame-ancestors 'none'" in policy, policy


def test_health_names_the_database_it_reads(client):
    body = client.get("/api/health").json()
    assert body["database_engine"] in ("postgres", "sqlite")
    assert "database_host" in body, body


def test_a_deployed_instance_refuses_to_fall_back_to_sqlite(monkeypatch):
    from app.db import Database

    monkeypatch.delenv("SQLITE_PATH", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("VERCEL", "1")
    try:
        Database(url="")
    except RuntimeError as exc:
        assert "DATABASE_URL is required" in str(exc)
    else:
        raise AssertionError("a deployed instance without DATABASE_URL must not fall back to SQLite")


def test_health_reports_the_commit_this_build_runs(client, monkeypatch):
    monkeypatch.setenv("VERCEL_GIT_COMMIT_SHA", "0123456789abcdef0123456789abcdef01234567")
    body = client.get("/api/health").json()
    assert body.get("commit") == "0123456789abcdef0123456789abcdef01234567", body
