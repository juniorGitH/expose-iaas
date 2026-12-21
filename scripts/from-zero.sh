#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Fichier .env créé depuis .env.example — changez les secrets hors démo."
fi
docker compose up -d --build
sleep 12
python3 iaas/scripts/inventory.py || python iaas/scripts/inventory.py
cat <<EOF
Portail     http://localhost:8080
Slides      http://localhost:8080/slides.html
SaaS        http://localhost:8000
PaaS        http://localhost:8001
Grafana     http://localhost:3000
SSH IaaS    ssh iaas@localhost -p 2222
Enquête     http://localhost:8000/survey
Restore     python iaas/scripts/backup.py ; python iaas/scripts/restore.py
EOF
