# Runbook — SaaS indisponible

## Symptôme
`http://localhost:8000/health` ne répond plus, ou Grafana montre `up{job="saas"} = 0`.

## Diagnostic
1. `docker ps -a` — le conteneur `iaas-saas` est-il running ?
2. `docker logs iaas-saas --tail 100`
3. `docker logs iaas-postgres --tail 50`
4. Vérifier l'espace disque et le réseau `iaas-data`

## Remédiation
```
docker compose up -d postgres saas
```
Si la base est corrompue :
```
python iaas/scripts/restore.py
```

## Escalade
Si le restore échoue, geler la démo SaaS et montrer IaaS + restore logs. Le récit reste l'IaaS.

## Post-mortem
Noter MTTR, cause, action. Script chaos : `python iaas/scripts/chaos_mttr.py`.
