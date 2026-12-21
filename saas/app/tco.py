"""Moteur TCO IaaS / PaaS / SaaS pour les scénarios S1, S2, S3.

Prix machine : tarifs publics relevés le 21 décembre 2026.
Les heures de setup/ops restent des estimations du journal de laboratoire,
pas des mesures fournisseurs.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any

# BCE, 21 décembre 2026 : 1 EUR = 1,0707 USD
USD_PER_EUR = 1.0707
PRICE_DATE = "2026-12-21"

SOURCES = [
    {
        "id": "hetzner-cpx",
        "label": "Hetzner Cloud Regular Performance (CPX22/CPX32/CPX42), EUR HT, IPv4 incluse — catalogue TCO IaaS commandable",
        "url": "https://www.hetzner.com/cloud/regular-performance/",
        "accessed": PRICE_DATE,
    },
    {
        "id": "hetzner-cx",
        "label": "Hetzner Cloud Cost-Optimized (CX23/CX33/CX43) — tarifs publiés, instances marquées indisponibles au 21 décembre 2026",
        "url": "https://www.hetzner.com/cloud/cost-optimized/",
        "accessed": PRICE_DATE,
    },
    {
        "id": "render",
        "label": "Render pricing — Hobby/Pro + compute Starter/Pro/4 CPU",
        "url": "https://render.com/pricing",
        "accessed": PRICE_DATE,
    },
    {
        "id": "github",
        "label": "GitHub Pricing — Free et Team 4 USD/utilisateur/mois",
        "url": "https://github.com/pricing",
        "accessed": PRICE_DATE,
    },
    {
        "id": "notion",
        "label": "Notion Pricing — Free, Plus 10 USD/siège/mois, offre Education",
        "url": "https://www.notion.com/pricing",
        "accessed": PRICE_DATE,
    },
    {
        "id": "ecb",
        "label": "BCE — taux de référence EUR/USD 1,0707 au 21 décembre 2026",
        "url": "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html",
        "accessed": PRICE_DATE,
    },
    {
        "id": "smic",
        "label": "Ministère du Travail — SMIC horaire brut 12,51 € au 1er décembre 2026",
        "url": "https://travail-emploi.gouv.fr/le-smic-salaire-minimum-de-croissance",
        "accessed": PRICE_DATE,
    },
    {
        "id": "aws",
        "label": "AWS EC2 On-Demand Linux, région EU (Paris) — grille publique (compute seul, EBS en sus)",
        "url": "https://aws.amazon.com/ec2/pricing/on-demand/",
        "accessed": PRICE_DATE,
    },
    {
        "id": "aws-price-map",
        "label": "AWS price map officielle EU (Paris) Linux, publication 2026-12-19 : t3.medium $0.0472/h, t3.xlarge $0.1888/h, t3.2xlarge $0.3776/h",
        "url": "https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/EU%20(Paris)/Linux/index.json",
        "accessed": PRICE_DATE,
    },
    {
        "id": "nist",
        "label": "NIST SP 800-145 — définition IaaS / PaaS / SaaS",
        "url": "https://csrc.nist.gov/pubs/sp/800/145/final",
        "accessed": PRICE_DATE,
    },
    {
        "id": "flexera",
        "label": "Flexera 2026 State of the Cloud — N=753, hybride 73 %, gaspillage IaaS/PaaS 29 %",
        "url": "https://resources.flexera.com/web/pdf/Flexera-State-of-the-Cloud-Report-2026.pdf",
        "accessed": PRICE_DATE,
    },
    {
        "id": "finops",
        "label": "FinOps Foundation — définition FinOps",
        "url": "https://www.finops.org/introduction/what-is-finops/",
        "accessed": PRICE_DATE,
    },
]


def usd_to_eur(amount_usd: float) -> float:
    return round(amount_usd / USD_PER_EUR, 2)


# Catalogue public utilisé pour le TCO (EUR HT / mois).
CATALOG = {
    "iaas": {
        "S1": {
            "sku": "Hetzner CPX22",
            "vcpu": 2,
            "ram_gb": 4,
            "storage_gb": 80,
            "egress_gb": 20000,
            "machine_eur_month": 16.99,
            "unavailable_sku": "Hetzner CX23",
            "unavailable_eur_month": 5.99,
            "aws_sku": "AWS t3.medium Paris (compute seul)",
            "aws_eur_month": usd_to_eur(0.0472 * 730),
        },
        "S2": {
            "sku": "Hetzner CPX32",
            "vcpu": 4,
            "ram_gb": 8,
            "storage_gb": 160,
            "egress_gb": 20000,
            "machine_eur_month": 30.49,
            "unavailable_sku": "Hetzner CX33",
            "unavailable_eur_month": 8.99,
            "aws_sku": "AWS t3.xlarge Paris (compute seul)",
            "aws_eur_month": usd_to_eur(0.1888 * 730),
        },
        "S3": {
            "sku": "Hetzner CPX42",
            "vcpu": 8,
            "ram_gb": 16,
            "storage_gb": 320,
            "egress_gb": 20000,
            "machine_eur_month": 59.49,
            "unavailable_sku": "Hetzner CX43",
            "unavailable_eur_month": 16.49,
            "aws_sku": "AWS t3.2xlarge Paris (compute seul)",
            "aws_eur_month": usd_to_eur(0.3776 * 730),
        },
    },
    "paas": {
        "S1": {
            "sku": "Render Hobby + Starter 0,5 CPU / 512 MB",
            "vcpu": 0.5,
            "ram_gb": 0.5,
            "storage_gb": 0,
            "egress_gb": 5,
            "machine_eur_month": usd_to_eur(7),
            "usd_month": 7.0,
        },
        "S2": {
            "sku": "Render Pro + compute 2 CPU / 4 GB",
            "vcpu": 2,
            "ram_gb": 4,
            "storage_gb": 0,
            "egress_gb": 25,
            "machine_eur_month": usd_to_eur(25 + 85),
            "usd_month": 110.0,
        },
        "S3": {
            "sku": "Render Pro + compute 4 CPU / 8 GB",
            "vcpu": 4,
            "ram_gb": 8,
            "storage_gb": 0,
            "egress_gb": 25,
            "machine_eur_month": usd_to_eur(25 + 175),
            "usd_month": 200.0,
        },
    },
    "saas": {
        "S1": {
            "sku": "GitHub Free + Notion Free / Education",
            "vcpu": 0,
            "ram_gb": 0,
            "storage_gb": 5,
            "egress_gb": 5,
            "machine_eur_month": 0.0,
            "usd_month": 0.0,
        },
        "S2": {
            "sku": "10 × (GitHub Team 4 USD + Notion Plus 10 USD)",
            "vcpu": 0,
            "ram_gb": 0,
            "storage_gb": 50,
            "egress_gb": 20,
            "machine_eur_month": usd_to_eur(10 * (4 + 10)),
            "usd_month": 140.0,
        },
        "S3": {
            "sku": "40 × (GitHub Team 4 USD + Notion Plus 10 USD)",
            "vcpu": 0,
            "ram_gb": 0,
            "storage_gb": 100,
            "egress_gb": 50,
            "machine_eur_month": usd_to_eur(40 * (4 + 10)),
            "usd_month": 560.0,
        },
    },
}

# Heures : journal de laboratoire / protocole pédagogique, non issues d'un tarif public.
LAB_HOURS = {
    "S1": {
        "iaas": {"setup_hours": 6.0, "ops_hours_month": 2.0, "time_to_first_deploy_min": 90, "control_score": 9, "lockin_score": 3, "raci_domains": 14},
        "paas": {"setup_hours": 1.5, "ops_hours_month": 0.4, "time_to_first_deploy_min": 20, "control_score": 6, "lockin_score": 6, "raci_domains": 7},
        "saas": {"setup_hours": 0.3, "ops_hours_month": 0.1, "time_to_first_deploy_min": 5, "control_score": 2, "lockin_score": 8, "raci_domains": 3},
    },
    "S2": {
        "iaas": {"setup_hours": 16.0, "ops_hours_month": 8.0, "time_to_first_deploy_min": 180, "control_score": 9, "lockin_score": 3, "raci_domains": 14},
        "paas": {"setup_hours": 4.0, "ops_hours_month": 2.0, "time_to_first_deploy_min": 35, "control_score": 6, "lockin_score": 6, "raci_domains": 7},
        "saas": {"setup_hours": 1.0, "ops_hours_month": 0.5, "time_to_first_deploy_min": 10, "control_score": 3, "lockin_score": 8, "raci_domains": 3},
    },
    "S3": {
        "iaas": {"setup_hours": 28.0, "ops_hours_month": 14.0, "time_to_first_deploy_min": 240, "control_score": 10, "lockin_score": 2, "raci_domains": 14},
        "paas": {"setup_hours": 8.0, "ops_hours_month": 4.0, "time_to_first_deploy_min": 45, "control_score": 6, "lockin_score": 7, "raci_domains": 7},
        "saas": {"setup_hours": 2.0, "ops_hours_month": 1.0, "time_to_first_deploy_min": 15, "control_score": 3, "lockin_score": 9, "raci_domains": 3},
    },
}

SCENARIO_META = {
    "S1": {"id": "S1", "name": "Projet étudiant individuel", "users": 1},
    "S2": {"id": "S2", "name": "Équipe de 5 à 15 utilisateurs avec CI fréquent", "users": 10},
    "S3": {"id": "S3", "name": "Mini-production pédagogique avec objectif de disponibilité", "users": 40},
}


def _build_scenarios() -> dict[str, dict[str, Any]]:
    scenarios: dict[str, dict[str, Any]] = {}
    for sid, meta in SCENARIO_META.items():
        row = dict(meta)
        for model in ("iaas", "paas", "saas"):
            merged = {}
            merged.update(CATALOG[model][sid])
            merged.update(LAB_HOURS[sid][model])
            row[model] = merged
        scenarios[sid] = row
    return scenarios


SCENARIOS: dict[str, dict[str, Any]] = _build_scenarios()

# SMIC horaire brut France, 1er décembre 2026 (source officielle).
HOURLY_RATE_EUR = 12.51


def _model_costs(model: dict[str, Any], hourly_rate: float) -> dict[str, Any]:
    setup_human = model["setup_hours"] * hourly_rate
    monthly_human = model["ops_hours_month"] * hourly_rate
    tco_1 = model["machine_eur_month"] + setup_human + monthly_human
    tco_12 = (model["machine_eur_month"] * 12) + setup_human + (monthly_human * 12)
    out = deepcopy(model)
    out.update(
        {
            "hourly_rate_eur": hourly_rate,
            "human_setup_eur": round(setup_human, 2),
            "human_month_eur": round(monthly_human, 2),
            "tco_1_month_eur": round(tco_1, 2),
            "tco_12_month_eur": round(tco_12, 2),
        }
    )
    return out


def estimate(scenario_id: str, hourly_rate: float = HOURLY_RATE_EUR) -> dict[str, Any]:
    if scenario_id not in SCENARIOS:
        raise ValueError(f"Scénario inconnu: {scenario_id}")
    scenario = SCENARIOS[scenario_id]
    models = {
        key: _model_costs(scenario[key], hourly_rate) for key in ("iaas", "paas", "saas")
    }
    cheapest_12 = min(models.items(), key=lambda kv: kv[1]["tco_12_month_eur"])[0]
    return {
        "scenario": {
            "id": scenario["id"],
            "name": scenario["name"],
            "users": scenario["users"],
        },
        "hourly_rate_eur": hourly_rate,
        "price_date": PRICE_DATE,
        "usd_per_eur": USD_PER_EUR,
        "models": models,
        "cheapest_12_month": cheapest_12,
        "sources": SOURCES,
        "reading": (
            "Prix machine issus des grilles publiques Hetzner CPX, Render, GitHub et Notion "
            f"au {PRICE_DATE}, convertis au taux BCE {USD_PER_EUR} USD/EUR. "
            "Les CX Hetzner restent publiés mais indisponibles à la commande ce jour-là. "
            "Le coût humain utilise le SMIC horaire brut 12,51 €. "
            "Les heures de setup/ops viennent du journal de laboratoire. "
            "L'IaaS maximise le contrôle ; elle n'est pas toujours le TCO le plus bas "
            "une fois les heures d'exploitation incluses."
        ),
    }


def all_estimates(hourly_rate: float = HOURLY_RATE_EUR) -> list[dict[str, Any]]:
    return [estimate(sid, hourly_rate) for sid in ("S1", "S2", "S3")]
