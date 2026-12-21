# Module comparatif SVN

Git/GitHub est le flux principal. SVN sert uniquement de volet pédagogique : modèle centralisé versus distribué.

## Intention
Montrer, sur un artefact IaaS (règle de firewall), la différence de workflow :

| Dimension | Git / GitHub | SVN |
|---|---|---|
| Topologie | Distribué | Centralisé |
| Commit hors-ligne | Oui | Non |
| Branche | Légère, PR | Copie de répertoire, plus lourde |
| Revue | Pull request | Commit revu a posteriori ou outil tiers |
| Lien IaaS | PR firewall Terraform | Même changement, sans PR native |

## Arborescence pédagogique
```
svn-module/
  trunk/firewall-rules.txt
  branches/
  tags/
```

## Commandes de démonstration (si `svn` est installé)
```
svnadmin create /tmp/iaas-svn
svn checkout file:///tmp/iaas-svn svn-work
mkdir -p svn-work/trunk
copy trunk/firewall-rules.txt svn-work/trunk/
svn add svn-work/trunk
svn commit svn-work -m "Ajoute la règle firewall IaaS"
```

Sous Windows, le même scénario peut être joué dans un conteneur :
```
docker run --rm -it -v ${PWD}:/repo ubuntu:24.04 bash -lc "apt-get update && apt-get install -y subversion && svn --version"
```

## Message pour l'exposé
SVN n'est pas un second système de production. Il sert à comparer les modèles de collaboration autour d'un changement d'infrastructure.
