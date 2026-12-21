"""Questionnaire d'enquête (blocs A–E) et statistiques descriptives / khi-deux."""
from __future__ import annotations

import json
import math
from collections import Counter, defaultdict
from typing import Any

LITERACY_ITEMS = [
    {
        "id": "q_ec2_saas",
        "text": "Amazon EC2 est un service SaaS.",
        "answer": False,
    },
    {
        "id": "q_iaas_os",
        "text": "En IaaS, le client est en général responsable des patchs du système d'exploitation.",
        "answer": True,
    },
    {
        "id": "q_gmail_iaas",
        "text": "Gmail est un exemple d'IaaS.",
        "answer": False,
    },
    {
        "id": "q_paas_runtime",
        "text": "Un PaaS gère typiquement le runtime et le déploiement, tandis que le client gère surtout le code.",
        "answer": True,
    },
    {
        "id": "q_saas_infra",
        "text": "Un SaaS n'utilise aucune infrastructure sous-jacente.",
        "answer": False,
    },
]

USAGE_SERVICES = [
    ("iaas_aws", "AWS EC2 / Lightsail", "IaaS"),
    ("iaas_azure", "Azure VM", "IaaS"),
    ("iaas_gcp", "Google Compute Engine", "IaaS"),
    ("iaas_other", "Autre IaaS (DO, Hetzner, Proxmox…)", "IaaS"),
    ("paas_heroku", "Heroku / Render / Railway", "PaaS"),
    ("paas_appengine", "Google App Engine / Azure App Service", "PaaS"),
    ("paas_vercel", "Vercel / Netlify", "PaaS"),
    ("saas_github", "GitHub / GitLab SaaS", "SaaS"),
    ("saas_google", "Google Workspace / Microsoft 365", "SaaS"),
    ("saas_notion", "Notion / Trello / Canva", "SaaS"),
    ("other", "Autre", "Autre"),
]

BRAKES = [
    ("card", "Carte bancaire / moyen de paiement"),
    ("complexity", "Complexité technique"),
    ("tutorial", "Manque de tutoriel"),
    ("billing_fear", "Peur de la facturation"),
    ("responsibility", "Charge de responsabilité perçue"),
    ("school", "Contrainte de stage ou d'école"),
    ("cost", "Coût"),
]


def score_literacy(payload: dict[str, Any]) -> int:
    score = 0
    for item in LITERACY_ITEMS:
        raw = payload.get(item["id"])
        if raw is None:
            continue
        value = str(raw).lower() in ("1", "true", "vrai", "yes", "oui")
        if value is item["answer"]:
            score += 1
    return score


def dominant_model(payload: dict[str, Any]) -> str:
    used = payload.get("services") or []
    if isinstance(used, str):
        used = [used]
    counts = Counter()
    mapping = {sid: family for sid, _label, family in USAGE_SERVICES}
    for sid in used:
        family = mapping.get(sid, "Autre")
        if family != "Autre":
            counts[family] += 1
    if not counts:
        return "Aucun"
    return counts.most_common(1)[0][0]


def chi_square_independence(table: list[list[int]]) -> dict[str, Any]:
    """Khi-deux d'indépendance. Retourne aussi une p-value approximative (survie χ²)."""
    rows = len(table)
    cols = len(table[0]) if table else 0
    if rows < 2 or cols < 2:
        return {"ok": False, "reason": "table trop petite"}
    row_sum = [sum(r) for r in table]
    col_sum = [sum(table[i][j] for i in range(rows)) for j in range(cols)]
    n = sum(row_sum)
    if n == 0:
        return {"ok": False, "reason": "effectif nul"}
    chi2 = 0.0
    min_expected = float("inf")
    for i in range(rows):
        for j in range(cols):
            expected = row_sum[i] * col_sum[j] / n
            min_expected = min(min_expected, expected)
            if expected > 0:
                chi2 += (table[i][j] - expected) ** 2 / expected
    df = (rows - 1) * (cols - 1)
    p = _chi2_sf(chi2, df)
    return {
        "ok": True,
        "chi2": round(chi2, 4),
        "df": df,
        "p_value": round(p, 6),
        "n": n,
        "min_expected": round(min_expected, 3),
        "valid_approx": min_expected >= 5,
    }


def _chi2_sf(x: float, k: int) -> float:
    """Survie χ² via série de la gamma incomplète (suffisant pour l'enquête)."""
    if x <= 0:
        return 1.0
    return 1.0 - _gammainc_lower(k / 2.0, x / 2.0)


def _gammainc_lower(s: float, x: float) -> float:
    if x < 0 or s <= 0:
        return 0.0
    # série
    term = 1.0 / s
    total = term
    for n in range(1, 200):
        term *= x / (s + n)
        total += term
        if abs(term) < 1e-12:
            break
    return min(1.0, total * math.exp(-x + s * math.log(x) - math.lgamma(s)))


def analyze(responses: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(responses)
    models = Counter(dominant_model(r) for r in responses)
    literacy_scores = [score_literacy(r) for r in responses]
    brakes = Counter()
    for r in responses:
        selected = r.get("brakes") or []
        if isinstance(selected, str):
            selected = [selected]
        for b in selected:
            brakes[b] += 1

    # Tableau : modèle dominant × littératie (faible 0-2 / haute 3-5)
    model_keys = ["IaaS", "PaaS", "SaaS", "Aucun"]
    table = []
    for mk in model_keys:
        low = high = 0
        for r, sc in zip(responses, literacy_scores):
            if dominant_model(r) != mk:
                continue
            if sc <= 2:
                low += 1
            else:
                high += 1
        table.append([low, high])

    familiarity_cloud = [int(r.get("fam_cloud") or 0) for r in responses]
    open_answers = [r.get("open_diff") or "" for r in responses]
    brakes_open = [r.get("open_brake") or "" for r in responses]

    return {
        "n": n,
        "target_n": 30,
        "meets_target": n >= 30,
        "dominant_model": dict(models),
        "literacy_mean": round(sum(literacy_scores) / n, 2) if n else 0,
        "literacy_distribution": dict(Counter(literacy_scores)),
        "brakes": dict(brakes),
        "chi2_model_vs_literacy": chi_square_independence(table) if n else {"ok": False},
        "contingency_model_literacy": {"rows": model_keys, "cols": ["littératie 0-2", "littératie 3-5"], "table": table},
        "fam_cloud_mean": round(sum(familiarity_cloud) / n, 2) if n else 0,
        "open_diff_samples": open_answers[:8],
        "open_brake_samples": brakes_open[:8],
        "h3_reading": (
            "H3 : si l'usage dominant est SaaS/PaaS et que le frein 'responsabilité' "
            "dépasse le frein 'coût', la sous-utilisation de l'IaaS s'explique davantage "
            "par la charge perçue que par le prix machine seul."
        ),
    }


def dumps(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False)
