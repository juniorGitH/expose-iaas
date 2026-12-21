import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(__file__).resolve().parents[1] / "test.db")
os.environ["SESSION_SECRET"] = "test_session_secret_32_characters_min"

from fastapi.testclient import TestClient

from app.db import Base, engine, init_db
from app.main import app
from app.survey import analyze, chi_square_independence
from app.tco import estimate


def setup_module():
    Base.metadata.drop_all(engine)
    init_db()


def test_health():
    with TestClient(app) as client:
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"
        assert r.json()["tenants"] >= 2


def test_login_and_tenant_isolation():
    with TestClient(app) as client:
        bad = client.post(
            "/login",
            data={"email": "alice@campus-a.local", "password": "wrong", "tenant": "campus-a"},
        )
        assert bad.status_code == 200
        ok = client.post(
            "/login",
            data={"email": "alice@campus-a.local", "password": "DemoPass123!", "tenant": "campus-a"},
            follow_redirects=False,
        )
        assert ok.status_code == 303
        inv = client.get("/api/inventory")
        assert inv.status_code == 200
        names = {row["name"] for row in inv.json()}
        assert "iaas-compute-lab" in names
        assert "campus-b-sandbox" not in names


def test_tco_engine():
    result = estimate("S1")
    assert result["hourly_rate_eur"] == 12.51
    assert result["models"]["iaas"]["machine_eur_month"] == 16.99
    assert result["models"]["paas"]["machine_eur_month"] == 6.54
    assert result["models"]["saas"]["machine_eur_month"] == 0.0
    assert result["models"]["iaas"]["raci_domains"] == 14
    assert result["models"]["saas"]["raci_domains"] == 3
    assert result["models"]["iaas"]["control_score"] > result["models"]["saas"]["control_score"]
    assert any(src["id"] == "hetzner-cpx" for src in result["sources"])
    assert any("render.com/pricing" in src["url"] for src in result["sources"])


def test_chi_square_and_survey_analysis():
    table = [[10, 20], [20, 10]]
    chi = chi_square_independence(table)
    assert chi["ok"] is True
    assert chi["chi2"] > 0
    stats = analyze(
        [
            {
                "services": ["saas_github"],
                "brakes": ["responsibility"],
                "fam_cloud": 3,
                "q_ec2_saas": "false",
                "q_iaas_os": "true",
                "q_gmail_iaas": "false",
                "q_paas_runtime": "true",
                "q_saas_infra": "false",
            }
        ]
    )
    assert stats["n"] == 1
    assert stats["literacy_mean"] == 5
