# L8 — Comparatif chiffré IaaS / PaaS / SaaS

Relevé tarifaire : **21 décembre 2026**. Bibliographie : `docs/sources.md`.  
Taux horaire par défaut : **SMIC brut 12,51 €/h** (ministère du Travail, 1er décembre 2026).  
Change : BCE **1 EUR = 1,0707 USD**.  
Le moteur vit dans `saas/app/tco.py` et dans CloudCost Lab.

Les **prix machine** sont des tarifs publics. Les **heures**, le **time-to-deploy**, le **contrôle**, le **lock-in** et le **RACI** restent des estimations du protocole pédagogique / journal de lab.

## Catalogue machine retenu

| Scénario | IaaS | PaaS | SaaS |
|---|---|---|---|
| S1 | Hetzner CPX22 — 16,99 € HT | Render Hobby + Starter 7 USD → 6,54 € | GitHub Free + Notion Free — 0 € |
| S2 | Hetzner CPX32 — 30,49 € HT | Render Pro 25 + 2 CPU/4 GB 85 USD → 102,74 € | 10 × (GitHub Team 4 + Notion Plus 10) USD → 130,76 € |
| S3 | Hetzner CPX42 — 59,49 € HT | Render Pro 25 + 4 CPU/8 GB 175 USD → 186,79 € | 40 × 14 USD → 523,02 € |

Sources : Hetzner Regular Performance, Render pricing, GitHub Pricing, Notion Pricing.  
Les CX23/CX33/CX43 (5,99 / 8,99 / 16,49 €) sont publiés mais **indisponibles** ce jour-là ; ils ne servent pas de facture TCO.  
Comparaison AWS Paris compute seul : t3.medium 32,18 €, t3.xlarge 128,72 €, t3.2xlarge 257,45 €/mois (EBS en sus).

## Métriques
TCO 1 et 12 mois, heures ops, vCPU/RAM/stockage/egress, time-to-first-deploy, score de contrôle, lock-in, domaines RACI actifs.

Formule : TCO 12 mois = machine × 12 + setup × 12,51 + ops × 12 × 12,51.

## S1 — Projet étudiant individuel

| Critère | IaaS CPX22 | PaaS Render Starter | SaaS Free |
|---|---|---|---|
| Machine €/mois | 16,99 | 6,54 | 0,00 |
| Setup (h) | 6 | 1,5 | 0,3 |
| Ops h/mois | 2 | 0,4 | 0,1 |
| Time-to-deploy | 90 min | 20 min | 5 min |
| Contrôle /10 | 9 | 6 | 2 |
| Lock-in /10 | 3 | 6 | 8 |
| Domaines RACI | 14 | 7 | 3 |
| TCO 12 mois | 579,18 € | 157,29 € | 18,77 € |

TCO 12 mois le plus bas : **SaaS**.

## S2 — Équipe 5–15, CI fréquent

| Critère | IaaS CPX32 | PaaS Render Pro + 2 CPU | SaaS 10 sièges |
|---|---|---|---|
| Machine €/mois | 30,49 | 102,74 | 130,76 |
| Setup (h) | 16 | 4 | 1 |
| Ops h/mois | 8 | 2 | 0,5 |
| TCO 12 mois | 1 767,00 € | 1 583,16 € | 1 656,69 € |

TCO 12 mois le plus bas : **PaaS**. L’IaaS reste moins chère **en machine seule** (30,49 € contre 102,74 € et 130,76 €) ; les 8 h d’ops mensuelles inversent le classement.

## S3 — Mini-production pédagogique

| Critère | IaaS CPX42 | PaaS Render Pro + 4 CPU | SaaS 40 sièges |
|---|---|---|---|
| Machine €/mois | 59,49 | 186,79 | 523,02 |
| Setup (h) | 28 | 8 | 2 |
| Ops h/mois | 14 | 4 | 1 |
| TCO 12 mois | 3 165,84 € | 2 942,04 € | 6 451,38 € |

TCO 12 mois le plus bas : **PaaS**. Le SaaS devient le plus cher dès que les sièges se multiplient.

## Lecture
L’IaaS gagne quand contrôle, portabilité, souveraineté, apprentissage ou construction de plateforme priment. PaaS/SaaS restent rationnels si time-to-market et réduction de responsabilité dominent. **L’IaaS n’est pas toujours le meilleur choix économique** une fois le coût humain inclus — le SMIC rend cette charge visible.

Contrepoints : free tiers, indisponibilité CX, EBS AWS, heures de lab à recalibrer en séance.

## Contexte externe (ne remplace pas l’enquête de classe)
Flexera 2026, N=753 : 73 % d’organisations en hybride ; gaspillage IaaS/PaaS estimé à 29 % ; 28 % prévoient d’étendre l’IaaS/PaaS public.  
Source : https://resources.flexera.com/web/pdf/Flexera-State-of-the-Cloud-Report-2026.pdf
