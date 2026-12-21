#!/bin/bash
set -euo pipefail
PASS="${SSH_PASSWORD:-labssh_change_me}"
echo "iaas:${PASS}" | chpasswd
# Pare-feu de base : responsabilité réseau côté client IaaS (best-effort dans le conteneur).
if command -v ufw >/dev/null 2>&1; then
  ufw --force reset >/dev/null 2>&1 || true
  ufw default deny incoming >/dev/null 2>&1 || true
  ufw default allow outgoing >/dev/null 2>&1 || true
  ufw allow 22/tcp >/dev/null 2>&1 || true
  ufw --force enable >/dev/null 2>&1 || true
fi
mkdir -p /data/backups /data/apps
chown -R iaas:iaas /data
exec /usr/sbin/sshd -D -e
