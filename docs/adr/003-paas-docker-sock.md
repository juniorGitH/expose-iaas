# ADR 003 — Mini-PaaS via Docker Engine de l'hôte

## Statut
Accepté

## Contexte
Un PaaS pédagogique doit montrer Git → image → URL sans Kubernetes.

## Décision
Le control plane monte le socket Docker de l'hôte, build, run, publie un port, expose logs et healthcheck. Sources Git limitées à GitHub/GitLab HTTPS ou sample local.

## Conséquences
Simple et démontrable. Le socket Docker est un privilège élevé : en vrai production on isolerait le builder. Cette limite est dite à l'oral — elle illustre justement une responsabilité IaaS/PaaS.
