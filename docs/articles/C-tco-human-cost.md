# TCO and Human Cost of IaaS versus PaaS and SaaS for Teaching Workloads

**Draft C — internal review.**

## Abstract
We compare IaaS, PaaS and SaaS on three pedagogical scenarios: an individual student project (S1), a 5–15 person team with frequent CI (S2), and a small teaching production with an availability goal (S3). Metrics include 1- and 12-month TCO, setup and monthly operations hours, resource sizing, time-to-first-deploy, control score, lock-in and active RACI domains. Machine prices are public list prices collected on 21 December 2026. Human time is priced at the French gross minimum wage. The comparison is designed to prevent a dogmatic claim that IaaS is always cheaper.

## Model
TCO_12 = 12 × machine + setup_hours × rate + 12 × ops_hours × rate.  
Default rate: **€12.51/h**, French SMIC brut from 1 December 2026 ([Ministère du Travail](https://travail-emploi.gouv.fr/le-smic-salaire-minimum-de-croissance)).  
USD list prices are converted at the ECB reference rate of 21 December 2026, **1 EUR = 1.0707 USD**.

Public catalogue used by the engine (`saas/app/tco.py`):

| Scenario | IaaS | PaaS | SaaS |
|---|---|---|---|
| S1 | Hetzner CPX22 €16.99 | Render Hobby + Starter $7 → €6.54 | GitHub Free + Notion Free €0 |
| S2 | Hetzner CPX32 €30.49 | Render Pro $25 + 2 CPU/4 GB $85 → €102.74 | 10 × (GitHub Team $4 + Notion Plus $10) → €130.76 |
| S3 | Hetzner CPX42 €59.49 | Render Pro $25 + 4 CPU/8 GB $175 → €186.79 | 40 seats → €523.02 |

Hetzner Cost-Optimized CX23/CX33/CX43 remain published at €5.99 / €8.99 / €16.49 but were marked unavailable on the collection date. Setup and operations hours are laboratory-journal estimates, not vendor SLAs.

Computed 12-month TCO at €12.51/h: S1 SaaS €18.77; S2 PaaS €1,583.16; S3 PaaS €2,942.04. IaaS keeps the lowest machine invoice in S2 and S3, then loses once human hours are included.

## Reading
IaaS maximises control and often reduces lock-in when containers and IaC are used, at the cost of longer time-to-first-deploy and higher human load. PaaS and SaaS remain rational when time-to-market and responsibility reduction dominate. FinOps for IaaS includes budgets, tags, shutdown and the human TCO that invoices never show. Flexera’s 2026 State of the Cloud survey (N=753) reports 73% hybrid estates and 29% estimated wasted IaaS/PaaS spend, which supports treating cost governance as an IaaS responsibility rather than a billing screenshot.

## Limitations
Opportunity rates vary. Free tiers can invert S1 rankings. Hetzner CX unavailability changes the IaaS invoice. AWS Paris figures in the engine are compute-only. The laboratory local machine cost is near zero, which must not be confused with public-cloud invoices. Hours are pedagogical estimates.

## Sources
- Hetzner Regular Performance: https://www.hetzner.com/cloud/regular-performance/
- Hetzner Cost-Optimized: https://www.hetzner.com/cloud/cost-optimized/
- Render: https://render.com/pricing
- GitHub: https://github.com/pricing
- Notion: https://www.notion.com/pricing
- ECB: https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html
- SMIC: https://travail-emploi.gouv.fr/le-smic-salaire-minimum-de-croissance
- AWS On-Demand: https://aws.amazon.com/ec2/pricing/on-demand/
- FinOps Foundation: https://www.finops.org/introduction/what-is-finops/
- Flexera 2026: https://resources.flexera.com/web/pdf/Flexera-State-of-the-Cloud-Report-2026.pdf
