# GitFlow du dépôt

Flux : `feature/*` → Pull Request vers `develop` → release vers `main`.

| Branche | Rôle |
|---|---|
| `main` | Versions présentables / tags |
| `develop` | Intégration continue des features |
| `feature/p0-cadrage` | Cahier des charges, RACI, backlog, ADR |
| `feature/p1-iaas` | Lab compute, IaC, backup/restore |
| `feature/p1-stack` | Compose, proxy, observabilité |
| `feature/p3-minipaas` | Mini-PaaS et sample `hello-iaas` |
| `feature/p4-saas` | CloudCost Lab multi-tenant |
| `feature/p2-cicd` | GitHub Actions et Docker CI |
| `feature/p5-mesures` | Enquête, TCO sourcé, comparatif |
| `feature/p6-soutenance` | Portail, slides, rapport, articles |

Règles :
- pas de push direct sur `main`
- une PR par étape
- Definition of Done : revue, CI, doc courte
