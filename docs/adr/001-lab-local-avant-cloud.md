# ADR 001 — Laboratoire local reproductible avant VM cloud

## Statut
Accepté

## Contexte
Le cahier exige une IaaS réelle. Une VM cloud low-cost est prévue (Terraform Hetzner), mais une soutenance et une CI doivent rester rejouables sans facture ni compte provider.

## Décision
Le laboratoire par défaut est local : instance compute SSH, volumes, réseaux filtrés, Compose. Terraform Hetzner reste le chemin cloud. Terraform Docker industrialise le même contrat en local.

## Conséquences
On démontre OS, SSH, backup, monitoring sans dépendre d'une carte bancaire. On documente clairement que le hardware local n'est pas un provider cloud. Le restore et le durcissement restent des responsabilités client.
