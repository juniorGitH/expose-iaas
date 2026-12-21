#!/usr/bin/env python3
"""Analyse descriptive de l'enquête (stats, tris, khi-deux)."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "saas"))

from app.survey import analyze  # noqa: E402


def load(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            payload = json.loads(row["payload_json"])
            if payload.get("is_pretest"):
                continue
            rows.append(payload)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(ROOT / "survey" / "data" / "demo_responses.csv"))
    parser.add_argument("--output", default=str(ROOT / "survey" / "output"))
    args = parser.parse_args()
    payloads = load(Path(args.input))
    stats = analyze(payloads)
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stats.json").write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
    md = [
        "# Analyse d'enquête",
        "",
        f"- N = {stats['n']} (cible ≥ 30 : {'oui' if stats['meets_target'] else 'non'})",
        f"- Littératie moyenne : {stats['literacy_mean']} / 5",
        f"- Familiarité cloud moyenne : {stats['fam_cloud_mean']} / 5",
        "",
        "## Usage dominant",
        "",
    ]
    for k, v in stats["dominant_model"].items():
        md.append(f"- {k}: {v}")
    md += ["", "## Freins", ""]
    for k, v in stats["brakes"].items():
        md.append(f"- {k}: {v}")
    chi = stats["chi2_model_vs_literacy"]
    md += ["", "## Khi-deux modèle × littératie", ""]
    if chi.get("ok"):
        md.append(
            f"χ²={chi['chi2']}, ddl={chi['df']}, p≈{chi['p_value']}, "
            f"approx. valide={chi['valid_approx']}"
        )
    else:
        md.append("Test non applicable.")
    md += ["", stats["h3_reading"], ""]
    (out / "stats.md").write_text("\n".join(md), encoding="utf-8")
    print((out / "stats.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
