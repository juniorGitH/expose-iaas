# L11 — Rapport technique

## 1. Sujet
Infrastructure as a Service. Problématique : quelles responsabilités concrètes l'IaaS impose-t-elle, et en quoi leur maîtrise est-elle stratégique face à une consommation PaaS/SaaS lorsque l'on mesure coûts, ressources, charge opérationnelle et contrôle ?

## 2. Architecture
Voir README. Couches IaaS → PaaS → SaaS → méthode.

## 3. Reproductibilité
Un profil intermédiaire suit `README.md` section « From zero to demo ». Cible : moins d'une heure avec Docker déjà installé.

## 4. Sécurité minimale
Secrets dans `.env`, SSH root désactivé, réseaux séparés, isolation tenant, sources Git allow-list. HTTPS : Caddy est prêt ; en local HTTP suffit. En exposition publique, activer TLS.

## 5. Observabilité
Healthchecks Compose, `/metrics`, Prometheus, Grafana, logs Docker.

## 6. Restore
Procédure L3. À exécuter une fois et coller la sortie JSON dans les annexes de soutenance.

## 7. Limites
- Lab local ≠ datacenter provider
- Jeu d'enquête démo ≠ N réel
- Mini-PaaS via docker.sock
- TCO : prix machine publics au 21 décembre 2026 (`docs/sources.md`) ; heures de lab à recalibrer
- CX Hetzner publiés mais indisponibles ce jour-là ; le catalogue TCO retient les CPX commandables
- Kubernetes hors MVP

## 8. Licence
MIT. Données d'enquête : anonymisées, usage pédagogique.
