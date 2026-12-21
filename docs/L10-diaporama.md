# L10 — Diaporama d’exposé

Support projetable : `landing/slides.html` (aussi http://localhost:8080/slides.html).  
Navigation : flèches gauche/droite, espace, ou clic.

Fil narratif obligatoire : chaque séquence se referme sur l’IaaS et la responsabilité.

## Plan (structure du cahier des charges)

1. Accroche — « Qui patch l’OS de votre cloud ? »
2. Définition IaaS et responsabilité partagée (NIST SP 800-145)
3. Importance de l’IaaS
4. Cartographie des responsabilités + RACI
5. Méthode : Scrum, Git/GitHub, SVN, CI/CD, IaC, Docker, virtualisation
6. Démonstrateur : IaaS, puis preuves PaaS et SaaS
7. Résultats chiffrés et enquête
8. Discussion : quand privilégier l’IaaS
9. Démo live, limites, publications
10. Questions

## Notes orateur (extraits)

- Ne pas transformer l’exposé en catalogue PaaS/SaaS.
- Afficher la matrice RACI, pas seulement un schéma cloud.
- Dire clairement que l’IaaS n’est **pas** toujours le meilleur choix économique.
- Citer les sources du 21 décembre 2026 : Hetzner CPX, Render, GitHub, Notion, BCE 1,0707, SMIC 12,51 € (`docs/sources.md`).
- Distinguer tarifs publics, heures de lab, enquête démo synthétique, et Flexera 2026 N=753.
- Le jeu d’enquête démo n’est pas un résultat de classe.
- Restore live si le temps le permet ; sinon montrer la sortie JSON déjà produite.

## Artefacts à projeter

- Board / backlog (`docs/backlog.md`)
- ADR `docs/adr/`
- Exemple de PR IaaS (firewall Terraform)
- Comparatif S1–S3 et page sources (`landing/sources.html`)
- Dashboard Grafana
- Isolation tenant Alice / Bob
