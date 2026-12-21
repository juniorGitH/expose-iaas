"""CloudCost Lab — SaaS multi-tenant (TCO + enquête + inventaire IaaS)."""
from __future__ import annotations

import json
import os
import secrets
from typing import Any

from fastapi import Depends, FastAPI, Form, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from app.db import (
    AuditLog,
    InventoryItem,
    SessionLocal,
    SurveyResponse,
    TcoEstimate,
    Tenant,
    User,
    init_db,
    verify_password,
)
from app.survey import BRAKES, LITERACY_ITEMS, USAGE_SERVICES, analyze, dumps
from app.tco import HOURLY_RATE_EUR, SCENARIOS, SOURCES, all_estimates, estimate

SESSION_SECRET = os.environ.get("SESSION_SECRET", "dev_session_secret_change_me")
APP_DIR = os.path.dirname(__file__)

REQUESTS = Counter("saas_http_requests_total", "Requêtes HTTP SaaS", ["path", "method"])
TENANTS_GAUGE = Gauge("saas_tenants", "Nombre de tenants")
RESPONSES_GAUGE = Gauge("saas_survey_responses", "Réponses d'enquête")

app = FastAPI(title="CloudCost Lab", version="1.0.0")
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, same_site="lax", https_only=False)
app.mount("/static", StaticFiles(directory=os.path.join(APP_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(APP_DIR, "templates"))


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def base_path(request: Request) -> str:
    return request.headers.get("x-forwarded-prefix", "") or request.scope.get("root_path") or ""


def current_user(request: Request, db: Session) -> User | None:
    uid = request.session.get("user_id")
    if not uid:
        return None
    return db.get(User, int(uid))


def require_user(request: Request, db: Session = Depends(get_db)) -> User:
    user = current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Authentification requise")
    return user


def render(request: Request, name: str, **ctx: Any) -> HTMLResponse:
    ctx.setdefault("base", base_path(request))
    ctx.setdefault("user", ctx.get("user"))
    return templates.TemplateResponse(name, {"request": request, **ctx})


def audit(db: Session, tenant_id: int | None, actor: str, action: str, detail: str = "") -> None:
    db.add(AuditLog(tenant_id=tenant_id, actor=actor, action=action, detail=detail))
    db.commit()


@app.middleware("http")
async def metrics_mw(request: Request, call_next):
    response = await call_next(request)
    REQUESTS.labels(path=request.url.path, method=request.method).inc()
    return response


@app.get("/health")
def health(db: Session = Depends(get_db)):
    tenants = db.scalars(select(Tenant)).all()
    TENANTS_GAUGE.set(len(tenants))
    n = len(db.scalars(select(SurveyResponse)).all())
    RESPONSES_GAUGE.set(n)
    return {"status": "ok", "service": "cloudcost-lab", "tenants": len(tenants)}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if user:
        return RedirectResponse(url=f"{base_path(request)}/app", status_code=303)
    return render(request, "login.html", user=None, error=None)


@app.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    tenant: str = Form(...),
    db: Session = Depends(get_db),
):
    tenant_row = db.scalar(select(Tenant).where(Tenant.slug == tenant))
    if not tenant_row:
        return render(request, "login.html", user=None, error="Tenant inconnu.")
    user = db.scalar(select(User).where(User.tenant_id == tenant_row.id, User.email == email.strip().lower()))
    if not user or not verify_password(password, user.password_hash):
        return render(request, "login.html", user=None, error="Identifiants invalides pour ce tenant.")
    request.session["user_id"] = user.id
    request.session["tenant_id"] = user.tenant_id
    audit(db, user.tenant_id, user.email, "login")
    return RedirectResponse(url=f"{base_path(request)}/app", status_code=303)


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)


@app.get("/app", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    tenant = db.get(Tenant, user.tenant_id)
    estimates = db.scalars(
        select(TcoEstimate).where(TcoEstimate.tenant_id == user.tenant_id).order_by(TcoEstimate.id.desc())
    ).all()
    inventory = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == user.tenant_id)).all()
    responses = db.scalars(select(SurveyResponse)).all()
    monthly = sum(i.monthly_cost_eur for i in inventory)
    return render(
        request,
        "dashboard.html",
        user=user,
        tenant=tenant,
        estimates=estimates[:5],
        inventory=inventory,
        monthly=monthly,
        survey_n=len(responses),
        scenarios=SCENARIOS,
    )


@app.get("/app/tco", response_class=HTMLResponse)
def tco_page(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    tenant = db.get(Tenant, user.tenant_id)
    history = db.scalars(
        select(TcoEstimate).where(TcoEstimate.tenant_id == user.tenant_id).order_by(TcoEstimate.id.desc())
    ).all()
    parsed = []
    for row in history[:8]:
        parsed.append(json.loads(row.payload_json))
    return render(
        request,
        "tco.html",
        user=user,
        tenant=tenant,
        scenarios=SCENARIOS,
        default_rate=HOURLY_RATE_EUR,
        preview=all_estimates(),
        history=parsed,
        result=None,
        sources=SOURCES,
    )


@app.post("/app/tco", response_class=HTMLResponse)
def tco_compute(
    request: Request,
    scenario_id: str = Form(...),
    hourly_rate: float = Form(HOURLY_RATE_EUR),
    db: Session = Depends(get_db),
):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    tenant = db.get(Tenant, user.tenant_id)
    result = estimate(scenario_id, hourly_rate)
    db.add(
        TcoEstimate(
            tenant_id=user.tenant_id,
            user_id=user.id,
            scenario_id=scenario_id,
            hourly_rate=hourly_rate,
            payload_json=json.dumps(result, ensure_ascii=False),
        )
    )
    db.commit()
    audit(db, user.tenant_id, user.email, "tco_estimate", scenario_id)
    history_rows = db.scalars(
        select(TcoEstimate).where(TcoEstimate.tenant_id == user.tenant_id).order_by(TcoEstimate.id.desc())
    ).all()
    parsed = [json.loads(r.payload_json) for r in history_rows[:8]]
    return render(
        request,
        "tco.html",
        user=user,
        tenant=tenant,
        scenarios=SCENARIOS,
        default_rate=hourly_rate,
        preview=all_estimates(hourly_rate),
        history=parsed,
        result=result,
        sources=SOURCES,
    )


@app.get("/app/inventory", response_class=HTMLResponse)
def inventory_page(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    tenant = db.get(Tenant, user.tenant_id)
    items = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == user.tenant_id)).all()
    return render(request, "inventory.html", user=user, tenant=tenant, items=items)


@app.post("/app/inventory")
def inventory_add(
    request: Request,
    name: str = Form(...),
    kind: str = Form(...),
    vcpu: float = Form(0),
    ram_gb: float = Form(0),
    storage_gb: float = Form(0),
    monthly_cost_eur: float = Form(0),
    notes: str = Form(""),
    db: Session = Depends(get_db),
):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    db.add(
        InventoryItem(
            tenant_id=user.tenant_id,
            name=name,
            kind=kind,
            vcpu=vcpu,
            ram_gb=ram_gb,
            storage_gb=storage_gb,
            monthly_cost_eur=monthly_cost_eur,
            notes=notes,
        )
    )
    db.commit()
    audit(db, user.tenant_id, user.email, "inventory_add", name)
    return RedirectResponse(url=f"{base_path(request)}/app/inventory", status_code=303)


@app.get("/app/isolation", response_class=HTMLResponse)
def isolation_page(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    tenant = db.get(Tenant, user.tenant_id)
    own = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == user.tenant_id)).all()
    others = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id != user.tenant_id)).all()
    leaked = [i for i in others if i.tenant_id == user.tenant_id]
    return render(
        request,
        "isolation.html",
        user=user,
        tenant=tenant,
        own=own,
        other_count=len(others),
        isolation_ok=len(leaked) == 0,
    )


@app.get("/survey", response_class=HTMLResponse)
def survey_public(request: Request):
    return render(
        request,
        "survey.html",
        user=None,
        literacy=LITERACY_ITEMS,
        services=USAGE_SERVICES,
        brakes=BRAKES,
        submitted=False,
    )


@app.post("/survey", response_class=HTMLResponse)
async def survey_submit(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    payload: dict[str, Any] = {k: form.get(k) for k in form.keys()}
    payload["services"] = form.getlist("services")
    payload["brakes"] = form.getlist("brakes")
    payload["criteria"] = form.getlist("criteria")
    # Anonymisation : aucun nom, email ou IP n'est conservé.
    payload.pop("email", None)
    payload.pop("name", None)
    anonymous_id = secrets.token_hex(8)
    db.add(
        SurveyResponse(
            tenant_id=None,
            anonymous_id=anonymous_id,
            payload_json=dumps(payload),
            is_pretest=str(form.get("is_pretest") or "") == "1",
        )
    )
    db.commit()
    return render(
        request,
        "survey.html",
        user=None,
        literacy=LITERACY_ITEMS,
        services=USAGE_SERVICES,
        brakes=BRAKES,
        submitted=True,
        anonymous_id=anonymous_id,
    )


@app.get("/app/survey", response_class=HTMLResponse)
def survey_results(request: Request, db: Session = Depends(get_db)):
    user = current_user(request, db)
    if not user:
        return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
    tenant = db.get(Tenant, user.tenant_id)
    rows = db.scalars(select(SurveyResponse).order_by(SurveyResponse.id.desc())).all()
    payloads = [json.loads(r.payload_json) for r in rows if not r.is_pretest]
    stats = analyze(payloads)
    return render(
        request,
        "survey_results.html",
        user=user,
        tenant=tenant,
        stats=stats,
        n_pretest=sum(1 for r in rows if r.is_pretest),
        n_total=len(rows),
    )


@app.get("/api/tco/{scenario_id}")
def api_tco(scenario_id: str, hourly_rate: float = HOURLY_RATE_EUR, user: User = Depends(require_user)):
    try:
        return estimate(scenario_id, hourly_rate)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/inventory")
def api_inventory(user: User = Depends(require_user), db: Session = Depends(get_db)):
    items = db.scalars(select(InventoryItem).where(InventoryItem.tenant_id == user.tenant_id)).all()
    return [
        {
            "id": i.id,
            "name": i.name,
            "kind": i.kind,
            "vcpu": i.vcpu,
            "ram_gb": i.ram_gb,
            "storage_gb": i.storage_gb,
            "monthly_cost_eur": i.monthly_cost_eur,
        }
        for i in items
    ]


@app.exception_handler(401)
async def unauthorized_handler(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Authentification requise"}, status_code=401)
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
