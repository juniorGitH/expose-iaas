#!/usr/bin/env python3
"""Inventaire des ressources du laboratoire IaaS et estimation de coût."""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "runtime" / "inventory.json"


def docker_ps() -> list[dict]:
    try:
        raw = subprocess.check_output(
            ["docker", "ps", "-a", "--format", "{{json .}}"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    rows = []
    for line in raw.splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def main() -> None:
    containers = docker_ps()
    budget = float(os.environ.get("CLOUD_BUDGET_EUR", "70"))
    alert = float(os.environ.get("BILLING_ALERT_EUR", "20"))
    monthly = 0.0  # lab local : coût machine ~ 0 ; cloud optionnel = tarif Hetzner CPX22 16,99 € HT
    inventory = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "environment": os.environ.get("ENVIRONMENT", "lab"),
        "budget_eur": budget,
        "alert_eur": alert,
        "monthly_machine_eur": monthly,
        "budget_ok": monthly <= budget,
        "alert": monthly >= alert,
        "resources": [
            {
                "name": c.get("Names"),
                "image": c.get("Image"),
                "status": c.get("Status"),
                "ports": c.get("Ports"),
            }
            for c in containers
        ],
        "responsibilities": [
            "compute",
            "network",
            "storage",
            "os-ssh",
            "runtime-docker",
            "observability",
            "backup",
            "finops",
        ],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(inventory, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(inventory, indent=2, ensure_ascii=False))
    if inventory["alert"]:
        print("ALERTE FACTURATION: le coût mensuel dépasse le seuil.")


if __name__ == "__main__":
    main()
