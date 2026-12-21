# L4 — Mini-PaaS sur IaaS

## MVP
- Déploiement depuis Git (ou sample local) vers image Docker puis URL HTTP
- Variables d'environnement
- Logs
- Healthcheck

## Usage démo
1. Ouvrir http://localhost:8001
2. Jeton = `PAAS_TOKEN`
3. Source `local://hello-iaas`
4. Publier
5. Ouvrir l'URL `http://localhost:8100` (ou port suivant)
6. Consulter `/health` de l'app et les logs dans la console

## Ce que le PaaS ne retire pas
La VM, Docker Engine, les ports, le proxy, les sauvegardes et le monitoring restent IaaS. Le PaaS industrialise seulement build/run.

## Sources autorisées
- `local://hello-iaas`
- `https://github.com/...`
- `https://gitlab.com/...`
