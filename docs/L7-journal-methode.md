# L7 — Journal de méthode (Scrum, Git, SVN)

## Scrum
- Sprints courts, review = incrément d'infra ou de preuve
- DoD : PR revue, CI verte, doc courte, métrique/coût si story ops
- Rétrospective : trois actions maximum

### Board (état de construction du dépôt)
| Colonne | Items |
|---|---|
| Done | B1–B13 (artefacts techniques et documentaires) |
| Doing | Collecte d'enquête réelle N≥30 |
| Todo | HTTPS public si exposition hors localhost |

### Indicateur de flux simple
- Stories Must : 13
- Terminées dans le dépôt : 13 artefacts livrés
- Restant humain : passation enquête, répétition orale, restore live

## Chronologie des sprints (reconstruction du travail)
| Sprint | Livré | Reporté | Abandonné |
|---|---|---|---|
| P0 | CdC, RACI, backlog | — | Catalogue centré PaaS |
| P1 | Lab IaaS, IaC, restore, monitoring | VM cloud payante | Kubernetes |
| P2 | CI, Docker, rituels | — | — |
| P3 | Mini-PaaS | Registry privée | Swarm avancé |
| P4 | SaaS multi-tenant CloudCost + enquête | CampusCloud Tasks | — |
| P5 | Comparatif, jeu d'enquête démo | Enquête réelle | DOI public |
| P6 | Slides, rapport, drafts | Oral | — |

## Journal de temps opérationnel (ordre de grandeur interne, à recalibrer en séance)

Ces heures ne sont **pas** des données fournisseurs. Elles alimentent le TCO humain, distinct des tarifs publics de `docs/sources.md`.
| Semaine | Heures IaaS | Heures applicatives | Commentaire |
|---|---|---|---|
| 1 | 10 | 2 | VM/lab, SSH, réseau, RACI |
| 2 | 8 | 4 | IaC, backup, monitoring |
| 3 | 4 | 10 | PaaS + SaaS |
| 4 | 5 | 6 | Mesures, restore, chaos, docs |
| Total | 27 | 22 | H1 : la charge IaaS est visible |

## Git / GitHub
Dépôt : https://github.com/juniorGitH/expose-iaas  
Flux principal : `feature/*` → PR vers `develop` → release vers `main`. Détail : `docs/gitflow.md`.  
Exemple de PR IaaS : durcissement firewall Terraform (`iaas/terraform/cloud-hetzner/main.tf`).

## SVN
Voir `svn-module/README.md`. Comparaison centralisé / distribué, pas un second flux de production.

## ADR
- `docs/adr/001-lab-local-avant-cloud.md`
- `docs/adr/002-cloudcost-comme-saas.md`
- `docs/adr/003-paas-docker-sock.md`

## Incident
Voir `docs/runbooks/incident-saas-down.md`.
