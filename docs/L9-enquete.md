# L9 — Enquête et analyse

## Protocole
- Questionnaire anonymisé, blocs A–E
- Prétest
- Cible N ≥ 30 ; sinon élargir aux classes voisines
- Stats descriptives, tris croisés, khi-deux si effectifs
- Cadre TAM/UTAUT : utilité perçue, facilité, norme (contrainte d'école), contrôle comportemental (responsabilité)
  - TAM2 : Venkatesh & Davis, 2000, DOI [10.1287/mnsc.46.2.186.11926](https://doi.org/10.1287/mnsc.46.2.186.11926)
  - UTAUT : Venkatesh, Morris, Davis & Davis, 2003, DOI [10.2307/30036540](https://doi.org/10.2307/30036540)
- Contexte externe distinct : Flexera 2026 State of the Cloud, N=753, hybride 73 %, gaspillage IaaS/PaaS 29 % ([PDF](https://resources.flexera.com/web/pdf/Flexera-State-of-the-Cloud-Report-2026.pdf))

## Outils
- Collecte : http://localhost:8000/survey
- Tableau de bord : http://localhost:8000/app/survey
- Analyse hors-ligne : `python survey/analysis.py`

## Jeu de démonstration
`survey/data/demo_responses.csv` (N=36) sert à faire tourner les figures **avant** la collecte réelle. Il est étiqueté comme tel et ne doit pas être présenté comme résultat empirique de la classe.

## H3
Si l'usage dominant est SaaS/PaaS et que le frein « responsabilité » dépasse le frein « coût », la sous-utilisation de l'IaaS s'explique davantage par la charge perçue que par le prix machine seul.
