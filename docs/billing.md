# Budget et alerte de facturation

- Plafond documenté : `CLOUD_BUDGET_EUR=70` (couvre une CPX42 à 59,49 € HT)
- Seuil d’alerte : `BILLING_ALERT_EUR=20` (une CPX22 à 16,99 € HT reste sous le seuil)
- Lab local Docker : coût machine proche de 0 ; le coût dominant est humain
- Cloud optionnel : Terraform Hetzner, défaut `cpx22`
  - Tarif public Regular Performance au 21 décembre 2026 : **16,99 € HT/mois**, 2 vCPU, 4 GB, 80 GB, 20 TB trafic UE
  - Source : https://www.hetzner.com/cloud/regular-performance/
  - CX23 à 5,99 € HT est publié mais marqué indisponible : https://www.hetzner.com/cloud/cost-optimized/
- Mitigation : free tier / crédits, extinction après démo, tags `project=expose-iaas`
- Script : `python iaas/scripts/inventory.py` affiche budget et alerte

Ne jamais laisser une VM cloud allumée hors fenêtre de démonstration.
