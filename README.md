# Exposé IaaS — laboratoire démonstratif

Sujet : **Infrastructure as a Service**. L’IaaS n’est pas seulement des machines virtuelles : c’est un **contrat de responsabilité**.

Dépôt : https://github.com/juniorGitH/expose-iaas  
GitFlow : `feature/*` → PR vers `develop` → release vers `main`. Détail : `docs/gitflow.md`.

Le mini-PaaS et le SaaS CloudCost Lab sont des **preuves** construites sur cette IaaS. Ils restent subordonnés au récit d’infrastructure.

Problématique : quelles responsabilités concrètes l’IaaS impose-t-elle, et en quoi leur maîtrise est-elle stratégique face à une consommation PaaS/SaaS lorsque l’on mesure coûts, ressources, charge opérationnelle et contrôle ?

## From zero to demo

Prérequis : Docker (Desktop sous Windows), Python 3.11+, un terminal. Cible : moins d’une heure si Docker est déjà installé.

```powershell
cd C:\Users\Emman\expose-iaas
Copy-Item .env.example .env   # déjà fait si .env existe
# Changez les secrets hors séance de démonstration
docker compose up -d --build
python iaas/scripts/inventory.py
```

Script Windows : `.\scripts\from-zero.ps1`  
Script Unix : `./scripts/from-zero.sh`

### Points d’accès

| Service | URL | Accès |
|---|---|---|
| Portail | http://localhost:8080 | — |
| Diaporama | http://localhost:8080/slides.html | — |
| Sources | http://localhost:8080/sources.html | — |
| SaaS CloudCost Lab | http://localhost:8000 | `alice@campus-a.local` / `DemoPass123!` tenant `campus-a` |
| Isolation | même URL | `bob@campus-b.local` / `DemoPass123!` tenant `campus-b` |
| Enquête | http://localhost:8000/survey | anonyme |
| Mini-PaaS | http://localhost:8001 | jeton `PAAS_TOKEN` (`.env`) |
| Grafana | http://localhost:3000 | `admin` / `GRAFANA_PASSWORD` |
| Prometheus | http://localhost:9090 | — |
| SSH IaaS | `ssh iaas@localhost -p 2222` | `SSH_PASSWORD` (root SSH désactivé) |

### Preuves à montrer en soutenance

1. **IaaS** : SSH, volume `/data`, réseaux filtrés, inventaire, Grafana.
2. **Restore** : `python iaas/scripts/backup.py` puis `python iaas/scripts/restore.py` → `restore_ok: true`.
3. **PaaS** : source `local://hello-iaas` → URL `http://localhost:8100`.
4. **SaaS** : Alice ne voit pas `campus-b-sandbox`.
5. **Méthode** : RACI, backlog, ADR, CI, journal de temps.

## Architecture

```
IaaS lab (compute SSH, volumes, réseau, backup, monitoring)
   └── Mini-PaaS (Git → image Docker → URL, env, logs, healthcheck)
         └── SaaS CloudCost Lab (auth, 2 tenants, TCO, inventaire, enquête)
Méthode : Scrum, Git/GitHub, module SVN, CI/CD, IaC, Docker
```

Lab local par défaut (coût machine ≈ 0, coût humain documenté). Staging IaC : `iaas/terraform/local`. Cloud optionnel : `iaas/terraform/cloud-hetzner` (plafond `docs/billing.md`).

## Livrables

| ID | Fichier / artefact |
|---|---|
| L1 | `docs/L1-cahier-des-charges.docx` |
| L2 | `docs/L2-raci-responsabilites.md` |
| L3 | `docs/L3-iaas-restore.md` + `iaas/` |
| L4 | `docs/L4-minipaas.md` + `paas/` |
| L5 | `docs/L5-saas.md` + `saas/` |
| L6 | `docs/L6-cicd-docker.md` + `.github/workflows/ci.yml` |
| L7 | `docs/L7-journal-methode.md` |
| L8 | `docs/L8-comparatif.md` |
| L9 | `docs/L9-enquete.md` + `survey/` |
| L10 | `docs/L10-diaporama.md` + `landing/slides.html` |
| L11 | `docs/L11-rapport-technique.md` |
| L12 | `docs/L12-articles.md` + `docs/articles/` |
| Sources | `docs/sources.md` + http://localhost:8080/sources.html |

## Tests

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r saas/requirements.txt -r paas/requirements.txt pytest httpx
pytest saas/tests -q
pytest paas/tests -q
python survey/analysis.py
```

## Données chiffrées et sources

Les prix machine du TCO sont des tarifs publics relevés le **21 décembre 2026** (Hetzner CPX, Render, GitHub, Notion), convertis au taux BCE **1,0707 USD/EUR**. Le taux humain par défaut est le **SMIC brut 12,51 €/h**. Détail et URLs : `docs/sources.md`.

Les heures d’exploitation restent celles du journal de laboratoire. Le jeu d’enquête démo reste synthétique.

## Hypothèses

- **H1** l’IaaS augmente le contrôle et transfère une responsabilité mesurable.
- **H2** construire PaaS + SaaS sur IaaS prouve une maîtrise infrastructurelle.
- **H3** la sous-utilisation étudiante de l’IaaS s’explique surtout par la responsabilité perçue.
- **H4** IaC, CI/CD et conteneurs industrialisent la responsabilité sans la supprimer.

Le jeu `survey/data/demo_responses.csv` est **synthétique**. Il ne remplace pas l’enquête réelle N ≥ 30.

## Licence

Code : MIT (`LICENSE`). Données d’enquête : anonymisées, usage pédagogique.
