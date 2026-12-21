#!/usr/bin/env python3
"""Sauvegarde infrastructure + applicative du laboratoire."""
from __future__ import annotations

import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKUP_ROOT = ROOT / "data" / "backups"


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> None:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dest = BACKUP_ROOT / stamp
    dest.mkdir(parents=True, exist_ok=True)

    # Dump PostgreSQL si le conteneur tourne.
    try:
        dump = dest / "cloudcost.sql"
        with dump.open("wb") as fh:
            subprocess.run(
                ["docker", "exec", "iaas-postgres", "pg_dump", "-U", "iaas", "cloudcost"],
                check=True,
                stdout=fh,
            )
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        (dest / "postgres-skip.txt").write_text(str(exc), encoding="utf-8")

    # Volume compute
    try:
        run(
            [
                "docker",
                "run",
                "--rm",
                "-v",
                "expose-iaas_iaas-data:/data:ro",
                "-v",
                f"{dest}:/backup",
                "alpine:3.20",
                "tar",
                "czf",
                "/backup/iaas-data.tgz",
                "-C",
                "/data",
                ".",
            ]
        )
    except subprocess.CalledProcessError as exc:
        (dest / "volume-skip.txt").write_text(str(exc), encoding="utf-8")

    # Copie des preuves documentaires critiques
    docs_dest = dest / "docs"
    shutil.copytree(ROOT / "docs", docs_dest, dirs_exist_ok=True)

    manifest = {
        "stamp": stamp,
        "path": str(dest),
        "contents": sorted(p.name for p in dest.iterdir()),
    }
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (BACKUP_ROOT / "LATEST").write_text(stamp, encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
