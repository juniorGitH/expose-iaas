# L6 — CI/CD et Docker

## Docker
Chaque runtime a un Dockerfile : SaaS, PaaS, compute-lab, hello-iaas. Compose assemble le laboratoire.

## CI GitHub Actions
Workflow `.github/workflows/ci.yml` :
1. tests SaaS
2. tests PaaS
3. build des images
4. smoke analyse d'enquête

Definition of Done : PR revue, CI verte, documentation courte, métrique ou coût si la story est opérationnelle.

## Staging
Le même `docker compose up --build` reproduit le staging local. Un déploiement cloud réutilise les images et Terraform Hetzner.

## Lecture IaaS
La CI réduit l'erreur humaine. Elle ne patch pas l'OS, ne restore pas toute seule et ne surveille pas le budget. H4 : l'industrialisation rend la responsabilité gouvernable, sans la supprimer.
