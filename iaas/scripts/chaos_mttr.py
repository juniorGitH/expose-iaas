#!/usr/bin/env python3
"""Chaos léger : arrêt d'un conteneur SaaS puis mesure du MTTR."""
from __future__ import annotations

import json
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "runtime" / "mttr.json"
TARGET = "iaas-saas"
HEALTH = "http://127.0.0.1:8000/health"


def healthy() -> bool:
    try:
        with urllib.request.urlopen(HEALTH, timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False


def main() -> None:
    before = healthy()
    t0 = time.time()
    subprocess.run(["docker", "stop", TARGET], check=True)
    time.sleep(1)
    subprocess.run(["docker", "start", TARGET], check=True)
    deadline = time.time() + 90
    recovered = False
    while time.time() < deadline:
        if healthy():
            recovered = True
            break
        time.sleep(1)
    mttr = round(time.time() - t0, 2)
    report = {
        "target": TARGET,
        "healthy_before": before,
        "recovered": recovered,
        "mttr_seconds": mttr,
        "note": "Chaos léger prévu au cahier des charges (arrêt de conteneur / mesure MTTR).",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not recovered:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
