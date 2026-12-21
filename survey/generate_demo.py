#!/usr/bin/env python3
"""Génère un jeu de démonstration N=36, clairement étiqueté comme illustratif."""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent / "data" / "demo_responses.csv"
random.seed(2026)

SERVICES_SAAS = ["saas_github", "saas_google", "saas_notion"]
SERVICES_PAAS = ["paas_vercel", "paas_heroku"]
SERVICES_IAAS = ["iaas_aws", "iaas_other"]


def literacy_answers(level: str) -> dict:
    # level high: mostly correct
    if level == "high":
        return {
            "q_ec2_saas": "false",
            "q_iaas_os": "true",
            "q_gmail_iaas": "false",
            "q_paas_runtime": "true",
            "q_saas_infra": "false",
        }
    if level == "mid":
        return {
            "q_ec2_saas": "true",
            "q_iaas_os": "true",
            "q_gmail_iaas": "false",
            "q_paas_runtime": "true",
            "q_saas_infra": "true",
        }
    return {
        "q_ec2_saas": "true",
        "q_iaas_os": "false",
        "q_gmail_iaas": "true",
        "q_paas_runtime": "false",
        "q_saas_infra": "true",
    }


def main() -> None:
    rows = []
    for i in range(36):
        # H3 illustrative: majorité SaaS/PaaS
        bucket = "saas" if i < 20 else ("paas" if i < 30 else "iaas")
        if bucket == "saas":
            services = random.sample(SERVICES_SAAS, k=2)
            brakes = ["responsibility", "complexity", "billing_fear"]
            lit = "low" if i % 3 else "mid"
        elif bucket == "paas":
            services = random.sample(SERVICES_PAAS + SERVICES_SAAS, k=2)
            brakes = ["complexity", "tutorial"]
            lit = "mid"
        else:
            services = SERVICES_IAAS[:1] + ["saas_github"]
            brakes = ["cost", "card"]
            lit = "high"
        payload = {
            "age": "18-21" if i % 4 else "22-25",
            "filiere": "informatique",
            "annee": "L3" if i % 2 else "M1",
            "stage": "oui" if i % 3 == 0 else "non",
            "fam_git": 3 + (i % 3),
            "fam_docker": 2 + (i % 3),
            "fam_cloud": 2 + (i % 4),
            "services": services,
            "frequence": "parfois",
            "contexte": "cours",
            "criteria": ["simplicite", "rapidite"],
            "brakes": brakes,
            "open_diff": "IaaS = machines, PaaS = déploiement, SaaS = application prête",
            "open_brake": "Je ne veux pas gérer les pannes et la facture tout seul."
            if bucket != "iaas"
            else "Le coût et le temps de configuration.",
            "is_pretest": False,
            "demo_dataset": True,
            **literacy_answers(lit),
        }
        rows.append(payload)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["anonymous_id", "payload_json", "note"])
        writer.writeheader()
        for i, payload in enumerate(rows, start=1):
            writer.writerow(
                {
                    "anonymous_id": f"demo{i:03d}",
                    "payload_json": json.dumps(payload, ensure_ascii=False),
                    "note": "JEU DE DEMONSTRATION — remplacer par l'enquête réelle N>=30",
                }
            )
    print(f"Wrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
