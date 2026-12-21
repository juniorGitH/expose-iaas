from fastapi.testclient import TestClient

from app.main import ALLOWED_GIT, SLUG_RE, app, parse_env


def test_health_endpoint():
    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["service"] == "mini-paas"


def test_login_required_for_api():
    with TestClient(app) as client:
        r = client.get("/api/apps")
        assert r.status_code == 401


def test_token_login():
    with TestClient(app) as client:
        r = client.post("/login", data={"token": "paas_lab_token_change_me"}, follow_redirects=False)
        assert r.status_code == 303
        apps = client.get("/api/apps")
        assert apps.status_code == 200


def test_slug_and_git_allowlist():
    assert SLUG_RE.match("hello-iaas")
    assert not SLUG_RE.match("NOPE")
    assert ALLOWED_GIT.match("https://github.com/example/app")
    assert not ALLOWED_GIT.match("http://evil.example/app")
    env = parse_env("APP_NAME=demo\n# comment\nFOO=bar")
    assert env["APP_NAME"] == "demo"
    assert env["FOO"] == "bar"
