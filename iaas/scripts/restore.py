#!/usr/bin/env python3
"""Restore testé : recharge le dernier dump PostgreSQL et le volume compute."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKUP_ROOT = ROOT / "data" / "backups"


def latest_dir() -> Path:
    marker = BACKUP_ROOT / "LATEST"
    if marker.exists():
        return BACKUP_ROOT / marker.read_text(encoding="utf-8").strip()
    dirs = sorted([p for p in BACKUP_ROOT.iterdir() if p.is_dir()])
    if not dirs:
        raise SystemExit("Aucune sauvegarde à restaurer.")
    return dirs[-1]


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, **kwargs)


def main() -> None:
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else latest_dir()
    sql = dest / "cloudcost.sql"
    report = {"restored_from": str(dest), "postgres": False, "volume": False}

    if sql.exists() and sql.stat().st_size > 0:
        # Restore réel : on vide le schéma avant de rejouer le dump.
        run(
            [
                "docker",
                "exec",
                "iaas-postgres",
                "psql",
                "-U",
                "iaas",
                "-d",
                "cloudcost",
                "-v",
                "ON_ERROR_STOP=1",
                "-c",
                "DROP SCHEMA public CASCADE; CREATE SCHEMA public; GRANT ALL ON SCHEMA public TO iaas; GRANT ALL ON SCHEMA public TO public;",
            ]
        )
        restored = subprocess.run(
            [
                "docker",
                "exec",
                "-i",
                "iaas-postgres",
                "psql",
                "-U",
                "iaas",
                "-d",
                "cloudcost",
                "-v",
                "ON_ERROR_STOP=1",
            ],
            input=sql.read_bytes(),
            check=False,
            capture_output=True,
        )
        if restored.returncode != 0:
            sys.stderr.write(restored.stderr.decode("utf-8", errors="replace"))
            raise SystemExit(restored.returncode)
        report["postgres"] = True

    archive = dest / "iaas-data.tgz"
    if archive.exists():
        run(
            [
                "docker",
                "run",
                "--rm",
                "-v",
                "expose-iaas_iaas-data:/data",
                "-v",
                f"{dest}:/backup",
                "alpine:3.20",
                "sh",
                "-c",
                "rm -rf /data/* /data/.[!.]* 2>/dev/null; tar xzf /backup/iaas-data.tgz -C /data",
            ]
        )
        report["volume"] = True

    if report["postgres"]:
        out = subprocess.check_output(
            [
                "docker",
                "exec",
                "iaas-postgres",
                "psql",
                "-U",
                "iaas",
                "-d",
                "cloudcost",
                "-tAc",
                "select count(*) from tenants;",
            ],
            text=True,
        )
        report["tenants"] = int(out.strip() or 0)
        report["restore_ok"] = report["tenants"] >= 2
    else:
        report["restore_ok"] = report["volume"]

    print(json.dumps(report, indent=2))
    if not report.get("restore_ok"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
