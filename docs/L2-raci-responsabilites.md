# L2 — Matrice des responsabilités et RACI

Sujet : IaaS. Cette matrice est le cœur du message. Le PaaS et le SaaS n'apparaissent que comme domaines encore assumés après obtention de la VM.

Référence : NIST SP 800-145 ([CSRC](https://csrc.nist.gov/pubs/sp/800/145/final), DOI [10.6028/NIST.SP.800-145](https://doi.org/10.6028/NIST.SP.800-145)) ; modèle de responsabilité partagée. FinOps : [définition FinOps Foundation](https://www.finops.org/introduction/what-is-finops/).

## 1. Carte shared responsibility

| Domaine | Provider IaaS (cloud public) | Client IaaS (nous) | Risque si omis |
|---|---|---|---|
| Physique / datacenter | Hardware, électricité, refroidissement | — (sauf on-prem) | Indisponibilité hors de notre main |
| Virtualisation | Hyperviseur, API | Dimensionnement VM, quotas | Surcoût, saturation |
| Réseau | Réseau sous-jacent | Firewall, DNS, TLS, exposition | Fuite, service exposé |
| Stockage brut | Volumes | FS, backup, chiffrement des données | Perte de données |
| OS | Image de base éventuelle | OS, patchs, comptes, SSH | Compromission |
| Runtime | — | Docker, proxy, SGBD | Panne applicative |
| PaaS | — (à construire) | Build, deploy, logs plateforme | Déploiements manuels fragiles |
| SaaS | — (à construire) | Code, multi-tenant, auth, métier | Fuite inter-tenant |
| IAM | IAM du compte cloud | Comptes OS, secrets, RBAC, clés CI | Élévation de privilège |
| Observabilité | Métriques hyperviseur limitées | Monitoring, alerting, logs | Incidents invisibles |
| Sécurité | Sécurité *du* cloud | Sécurité *dans* le cloud | CVE, exposition |
| Continuité | SLA infrastructure | Backup, restore testé, runbooks | Perte durable |
| FinOps | Facturation brute | Budgets, tags, extinction, TCO humain | Facture imprévue |
| Conformité | Certifications provider | Enquête anonymisée, licences | Risque éthique / légal |

En laboratoire local / on-prem, les cases « provider » basculent aussi de notre côté.

## 2. RACI projet

R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Activité | PO | SM | Référent IaaS | Dev PaaS/SaaS | Enquête |
|---|---|---|---|---|---|
| Cadrage sujet IaaS | A | C | C | I | I |
| Provisionnement VM / lab | I | I | A/R | C | I |
| Firewall, SSH, patchs | I | I | A/R | I | I |
| IaC Terraform/Ansible | C | I | A/R | C | I |
| Backup / restore | I | I | A/R | C | I |
| Mini-PaaS | C | I | C | A/R | I |
| SaaS multi-tenant | C | I | I | A/R | C |
| CI/CD | I | C | C | A/R | I |
| Observabilité | I | I | A/R | C | I |
| FinOps / budget | A | I | R | I | I |
| Enquête et éthique | C | I | I | I | A/R |
| Slides / récit IaaS | A | R | C | C | C |
| Articles | A | I | C | C | R |

Les rôles nominatifs se remplissent dans la section Validation du cahier des charges.

## 3. Preuves techniques associées

- SSH durci : `iaas/lab/sshd_config`
- Firewall / réseau : Compose networks + Terraform firewall Hetzner
- Restore : `iaas/scripts/backup.py` puis `restore.py`
- Monitoring : Prometheus / Grafana
- Isolation tenant : page SaaS `/app/isolation`
- Secrets hors dépôt : `.env` (non versionné)
