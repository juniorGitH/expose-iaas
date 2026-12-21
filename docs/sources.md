# Sources des données en ligne

Relevé : **21 décembre 2026**. Les prix machine du comparatif TCO viennent de ces pages. Les heures de setup/ops, les scores de contrôle/lock-in et le RACI restent des artefacts du projet (journal, protocole pédagogique), pas des tarifs web.

Conversion USD → EUR : diviser par le taux BCE du jour, **1 EUR = 1,0707 USD**.
Exemple : 7 USD → 6,54 € ; 110 USD → 102,74 € ; 140 USD → 130,76 €.

## Tarifs utilisés dans le TCO

| Usage | Offre | Prix publié | Prix TCO | Source |
|---|---|---|---|---|
| IaaS S1 | Hetzner CPX22 (2 vCPU, 4 GB, 80 GB) | 16,99 € HT/mois | 16,99 € | https://www.hetzner.com/cloud/regular-performance/ |
| IaaS S2 | Hetzner CPX32 (4 vCPU, 8 GB, 160 GB) | 30,49 € HT/mois | 30,49 € | même page |
| IaaS S3 | Hetzner CPX42 (8 vCPU, 16 GB, 320 GB) | 59,49 € HT/mois | 59,49 € | même page |
| PaaS S1 | Render Hobby 0 USD + Starter 0,5 CPU / 512 MB | 7 USD/mois | 6,54 € | https://render.com/pricing |
| PaaS S2 | Render Pro 25 USD + compute 2 CPU / 4 GB 85 USD | 110 USD/mois | 102,74 € | même page |
| PaaS S3 | Render Pro 25 USD + compute 4 CPU / 8 GB 175 USD | 200 USD/mois | 186,79 € | même page |
| SaaS S1 | GitHub Free + Notion Free / Education | 0 | 0 € | https://github.com/pricing · https://www.notion.com/pricing |
| SaaS S2 | 10 × (GitHub Team 4 USD + Notion Plus 10 USD) | 140 USD/mois | 130,76 € | mêmes pages |
| SaaS S3 | 40 × (GitHub Team 4 USD + Notion Plus 10 USD) | 560 USD/mois | 523,02 € | mêmes pages |
| Taux humain | SMIC horaire brut France | 12,51 €/h depuis le 1er décembre 2026 | 12,51 €/h | https://travail-emploi.gouv.fr/le-smic-salaire-minimum-de-croissance |
| Change | BCE EUR/USD | 1,0707 | — | https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html |

Hetzner Regular Performance : prix « from /month », hors TVA, 20 TB de trafic inclus en UE. Localisation NBG1/HEL1 selon le SKU ; le TCO retient le prix plancher publié.

## Catalogue Hetzner CX — publié, indisponible

Au 21 décembre 2026, la page Cost-Optimized affiche CX23 **5,99 €**, CX33 **8,99 €**, CX43 **16,49 €** HT/mois, toutes marquées **not available**. Ces tarifs sont cités comme référence, pas comme facture commandable.

Source : https://www.hetzner.com/cloud/cost-optimized/

## Comparaison AWS (compute seul)

Grille officielle On-Demand Linux, région EU (Paris), publication de la price map AWS le 19 décembre 2026. Mensuel = horaire × 730 h, converti BCE. Le disque EBS n’est pas inclus (les instances t3 sont « EBS only »).

| SKU | USD/h | ≈ €/mois compute | Source |
|---|---|---|---|
| t3.medium (2 vCPU, 4 GiB) | 0,0472 | 32,18 | price map Paris + https://aws.amazon.com/ec2/pricing/on-demand/ |
| t3.xlarge (4 vCPU, 16 GiB) | 0,1888 | 128,72 | mêmes sources |
| t3.2xlarge (8 vCPU, 32 GiB) | 0,3776 | 257,45 | mêmes sources |

Price map : https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/EU%20(Paris)/Linux/index.json

## Contexte d’adoption et définitions

- NIST SP 800-145, *The NIST Definition of Cloud Computing* (Mell & Grance, 2011). https://csrc.nist.gov/pubs/sp/800/145/final · DOI https://doi.org/10.6028/NIST.SP.800-145
- FinOps Foundation, définition FinOps (mise à jour décembre 2026) : cadre opérationnel et pratique culturelle qui maximise la valeur métier de la technologie. https://www.finops.org/introduction/what-is-finops/
- Flexera 2026 State of the Cloud Report, N=753 : 73 % des organisations en hybride ; gaspillage estimé IaaS/PaaS 29 % ; 28 % prévoient d’étendre l’usage IaaS/PaaS public. https://resources.flexera.com/web/pdf/Flexera-State-of-the-Cloud-Report-2026.pdf
- TAM2 : Venkatesh & Davis, *A Theoretical Extension of the Technology Acceptance Model*, Management Science 46(2), 2000. DOI https://doi.org/10.1287/mnsc.46.2.186.11926
- UTAUT : Venkatesh, Morris, Davis & Davis, *User Acceptance of Information Technology: Toward a Unified View*, MIS Quarterly 27(3), 2003. DOI https://doi.org/10.2307/30036540

## Ce qui n’est pas une donnée en ligne

- Heures de setup et d’ops des scénarios S1–S3 : journal de laboratoire (`docs/L7-journal-methode.md`).
- Scores de contrôle, lock-in, domaines RACI : matrice L2.
- Jeu d’enquête `survey/data/demo_responses.csv` (N=36) : **synthétique**, distinct de Flexera et d’une collecte de classe N ≥ 30.
- Lab Docker local : coût machine proche de 0 ; le TCO public ci-dessus sert au comparatif cloud, pas à la facture du laptop.

## Moteur

`saas/app/tco.py` encode ce catalogue. CloudCost Lab affiche les SKU et les liens de sources sur `/app/tco`.
