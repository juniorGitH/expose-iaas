"""Mini-PaaS : déploiement Git → image Docker → URL HTTP, avec env, logs et healthcheck."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any

import docker
from docker.errors import DockerException, NotFound
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest
from starlette.middleware.sessions import SessionMiddleware

PAAS_TOKEN = os.environ.get("PAAS_TOKEN", "paas_lab_token_change_me")
DOCKER_NETWORK = os.environ.get("DOCKER_NETWORK", "iaas-app")
WORK = Path(os.environ.get("PAAS_WORK", str(Path.cwd() / "work")))
_default_samples = "/samples" if Path("/samples").exists() else str(Path(__file__).resolve().parents[2] / "samples")
SAMPLES = Path(os.environ.get("PAAS_SAMPLES", _default_samples))
APP_DIR = Path(__file__).resolve().parent
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,30}$")
ALLOWED_GIT = re.compile(r"^https://(github\.com|gitlab\.com)/[\w./-]+$")

WORK.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Mini-PaaS IaaS Lab", version="1.0.0")
app.add_middleware(SessionMiddleware, secret_key=PAAS_TOKEN, same_site="lax")
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))

DEPLOYS = Counter("paas_deploys_total", "Déploiements PaaS", ["status"])
APPS_GAUGE = Gauge("paas_apps", "Applications gérées")
STATE: dict[str, dict[str, Any]] = {}


def client():
    return docker.from_env()


def base_path(request: Request) -> str:
    return request.headers.get("x-forwarded-prefix", "") or ""


def require_auth(request: Request) -> None:
    if request.session.get("paas_ok"):
        return
    token = request.headers.get("x-paas-token") or request.query_params.get("token")
    if token == PAAS_TOKEN:
        request.session["paas_ok"] = True
        return
    raise HTTPException(status_code=401, detail="Jeton PaaS requis")


def refresh_state() -> None:
    try:
        cli = client()
        for container in cli.containers.list(all=True, filters={"label": "expose.iaas.paas"}):
            slug = container.labels.get("expose.iaas.slug")
            if not slug:
                continue
            ports = container.attrs.get("NetworkSettings", {}).get("Ports") or {}
            host_port = None
            for bindings in ports.values():
                if bindings:
                    host_port = bindings[0].get("HostPort")
                    break
            STATE.setdefault(slug, {})
            STATE[slug].update(
                {
                    "slug": slug,
                    "status": container.status,
                    "container_id": container.short_id,
                    "url": f"http://localhost:{host_port}" if host_port else None,
                    "health": _health(container) if container.status == "running" else "stopped",
                }
            )
        APPS_GAUGE.set(len(STATE))
    except DockerException:
        APPS_GAUGE.set(len(STATE))


def _health(container) -> str:
    try:
        container.reload()
        health = container.attrs.get("State", {}).get("Health", {}).get("Status")
        return health or container.status
    except Exception:
        return "unknown"


def allocate_port() -> int:
    used = set()
    try:
        for c in client().containers.list(all=True):
            ports = c.attrs.get("NetworkSettings", {}).get("Ports") or {}
            for bindings in ports.values():
                if not bindings:
                    continue
                for b in bindings:
                    if b.get("HostPort"):
                        used.add(int(b["HostPort"]))
    except DockerException:
        pass
    for port in range(8100, 8120):
        if port not in used:
            return port
    raise RuntimeError("Plus de ports disponibles (8100-8119)")


def resolve_source(source: str, dest: Path) -> str:
    source = source.strip()
    if source in ("local://hello-iaas", "/samples/hello-iaas", "hello-iaas"):
        src = SAMPLES / "hello-iaas"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest)
        return "local-sample"
    if ALLOWED_GIT.match(source):
        if dest.exists():
            shutil.rmtree(dest)
        subprocess.run(["git", "clone", "--depth", "1", source, str(dest)], check=True, timeout=120)
        return "git"
    raise HTTPException(
        status_code=400,
        detail="Source refusée. Utilisez local://hello-iaas ou une URL https GitHub/GitLab.",
    )


def parse_env(raw: str) -> dict[str, str]:
    env: dict[str, str] = {}
    for line in (raw or "").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


@app.get("/health")
def health():
    docker_ok = True
    try:
        client().ping()
    except Exception:
        docker_ok = False
    return {"status": "ok" if docker_ok else "degraded", "docker": docker_ok, "service": "mini-paas"}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    if not request.session.get("paas_ok"):
        return templates.TemplateResponse(
            "login.html", {"request": request, "base": base_path(request), "error": None}
        )
    refresh_state()
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "base": base_path(request), "apps": list(STATE.values()), "error": None},
    )


@app.post("/login")
def login(request: Request, token: str = Form(...)):
    if token != PAAS_TOKEN:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "base": base_path(request), "error": "Jeton invalide."},
        )
    request.session["paas_ok"] = True
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)


@app.post("/deploy")
def deploy(
    request: Request,
    slug: str = Form(...),
    source: str = Form("local://hello-iaas"),
    env_text: str = Form(""),
):
    require_auth(request)
    slug = slug.strip().lower()
    if not SLUG_RE.match(slug):
        raise HTTPException(status_code=400, detail="Slug invalide")
    workdir = WORK / f"{slug}-{uuid.uuid4().hex[:8]}"
    origin = resolve_source(source, workdir)
    dockerfile = workdir / "Dockerfile"
    if not dockerfile.exists():
        raise HTTPException(status_code=400, detail="Dockerfile introuvable dans la source")
    image_tag = f"paas-{slug}:{int(time.time())}"
    cli = client()
    try:
        cli.images.build(path=str(workdir), tag=image_tag, rm=True)
        try:
            old = cli.containers.get(f"paas-app-{slug}")
            old.remove(force=True)
        except NotFound:
            pass
        host_port = allocate_port()
        env = parse_env(env_text)
        env.setdefault("APP_NAME", slug)
        container = cli.containers.run(
            image_tag,
            name=f"paas-app-{slug}",
            detach=True,
            ports={"8080/tcp": host_port},
            environment=env,
            labels={"expose.iaas.paas": "1", "expose.iaas.slug": slug},
            restart_policy={"Name": "unless-stopped"},
            network=DOCKER_NETWORK,
            healthcheck={
                "test": ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')"],
                "interval": 10_000_000_000,
                "timeout": 3_000_000_000,
                "retries": 5,
            },
        )
        STATE[slug] = {
            "slug": slug,
            "status": container.status,
            "container_id": container.short_id,
            "url": f"http://localhost:{host_port}",
            "image": image_tag,
            "origin": origin,
            "health": "starting",
            "env_keys": list(env.keys()),
        }
        DEPLOYS.labels(status="ok").inc()
    except Exception as exc:
        DEPLOYS.labels(status="error").inc()
        raise HTTPException(status_code=500, detail=f"Échec de déploiement: {exc}") from exc
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)


@app.get("/apps/{slug}/logs", response_class=HTMLResponse)
def logs_page(slug: str, request: Request):
    require_auth(request)
    try:
        container = client().containers.get(f"paas-app-{slug}")
        logs = container.logs(tail=200).decode("utf-8", errors="replace")
        health = _health(container)
        status = container.status
    except NotFound:
        raise HTTPException(status_code=404, detail="Application introuvable")
    return templates.TemplateResponse(
        "logs.html",
        {
            "request": request,
            "base": base_path(request),
            "slug": slug,
            "logs": logs,
            "health": health,
            "status": status,
            "meta": STATE.get(slug, {}),
        },
    )


@app.post("/apps/{slug}/stop")
def stop_app(slug: str, request: Request):
    require_auth(request)
    try:
        client().containers.get(f"paas-app-{slug}").stop()
    except NotFound:
        raise HTTPException(status_code=404, detail="Application introuvable")
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)


@app.get("/api/apps")
def api_apps(request: Request):
    require_auth(request)
    refresh_state()
    return list(STATE.values())


@app.exception_handler(401)
async def unauthorized(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": "Jeton PaaS requis"}, status_code=401)
    return RedirectResponse(url=f"{base_path(request)}/", status_code=303)
