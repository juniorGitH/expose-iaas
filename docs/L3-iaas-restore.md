# L3 — IaaS de laboratoire, IaC et restore

## Environnements
- **lab local** (défaut) : `docker compose` + instance `compute-lab` SSH `:2222`
- **staging IaC** : Terraform Docker `iaas/terraform/local` (port SSH 2223)
- **production lab cloud** (optionnel) : Terraform Hetzner `iaas/terraform/cloud-hetzner`, défaut `cpx22` (16,99 € HT/mois au 21 décembre 2026, `docs/billing.md`)

## Ce que nous opérons
- Compute : conteneur/VM Ubuntu, compte `iaas`, pas de root SSH
- Réseau filtré : réseaux `iaas-edge`, `iaas-app`, `iaas-data` (interne)
- Volumes persistants : `pgdata`, `iaas-data`
- Inventaire : `python iaas/scripts/inventory.py`
- Budget : `docs/billing.md`

## Accès SSH
```
ssh iaas@localhost -p 2222
```
Mot de passe : `SSH_PASSWORD` dans `.env`.

## IaC
```
# local (Terraform via Docker)
docker run --rm -v ${PWD}:/workspace -w /workspace/iaas/terraform/local hashicorp/terraform:1.9 init
```
Ansible :
```
docker run --rm --network host -v ${PWD}/iaas/ansible:/ansible cytopia/ansible:latest ansible-playbook -i inventory.ini harden.yml
```

## Backup
```
python iaas/scripts/backup.py
```

## Restore (à exécuter au moins une fois avant soutenance)
```
python iaas/scripts/backup.py
python iaas/scripts/restore.py
```
Le restore vide le schéma PostgreSQL puis rejoue le dump, et restaure le volume `/data`.
Critère de succès : `restore_ok: true` et `tenants >= 2`.

## Durcissement démontré
- `PermitRootLogin no`
- `MaxAuthTries 3`
- utilisateur dédié
- secrets hors dépôt
