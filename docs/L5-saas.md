# L5 — SaaS CloudCost Lab

Scénario retenu : **option B CloudCost Lab**, enrichi de l'enquête (option C) parce que les deux alimentent l'argumentaire IaaS.

## MVP
- Authentification
- Au moins deux tenants isolés (`campus-a`, `campus-b`)
- Fonction métier réelle : estimateur TCO IaaS / PaaS / SaaS (tarifs publics + SMIC, sources sur `/app/tco`)
- Inventaire / FinOps (`campus-b-sandbox` = tarif Hetzner CPX22 16,99 € HT)
- Questionnaire et tableau de bord

## Comptes de démonstration
| Tenant | Email | Mot de passe |
|---|---|---|
| campus-a | alice@campus-a.local | DemoPass123! |
| campus-a | claire@campus-a.local | DemoPass123! |
| campus-b | bob@campus-b.local | DemoPass123! |

Alice ne voit pas `campus-b-sandbox`. C'est la preuve d'isolation.

## Responsabilité restante
Même en SaaS *pour nos utilisateurs*, nous restons opérateurs IaaS : base, auth, isolation, sauvegarde, logs, coût.
