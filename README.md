# TP8 — CI/CD et GitOps

El Abdellaoui Moad · ENSAH · 2026/2027

Dépôt : https://github.com/moadabdou/k8s-tp-moad

Le chart et l’API du TP7 sont repris. GitHub Actions exécute pytest avant de construire et publier une image GHCR étiquetée avec le SHA, puis écrit ce tag dans `ensah-app/values-dev.yaml`. Argo CD réconcilie dev avec prune et selfHeal ; prod dispose d’une Application sans synchronisation automatique.

## Environnement de la séance

Cluster kind `tp7-k8s`, Kubernetes 1.37.0, un nœud (machine 7,5 Gio). Argo CD 3.6.6, Envoy Gateway et Secrets/PVC issus du TP7. Les clusters précédents sont arrêtés. Le Secret `db-cred` est provisionné hors Git ; ne jamais publier son contenu.

L’Application conserve `releaseName: app-dev`. Désinstaller la release Helm avant de laisser Argo CD gérer dev. Les CRD Gateway API et Envoy sont des prérequis de plateforme. L’Application prod est une configuration prête pour promotion ; son activation requiert d’abord le transfert de la release Helm prod.

## Reproduction

1. Adapter les URL GitHub et GHCR au compte utilisé ; autoriser les écritures du workflow et rendre l’image publique.
2. Installer Argo CD avec le manifeste officiel (version de la séance : v3.6.6).
3. Appliquer `argocd/lab-health.yaml` sur kind : la Gateway n’a pas d’adresse LoadBalancer, sa condition Accepted est complétée par de vrais contrôles HTTP du proxy. Ce réglage ne doit pas remplacer le contrôle Programmed sur une plateforme avec LoadBalancer.
4. Créer le Secret hors Git, puis appliquer `argocd/app-dev.yaml`.
5. Placer le kubeconfig local dans `.state/kubeconfig`, avec mode 600. Les scripts ciblent uniquement kind-tp7-k8s.
6. Pour les captures, ouvrir un port-forward local du serveur Argo CD sur 8888 (HTTP interne dans le lab). `scripts/capture.cjs` utilise Chrome et playwright-core présents dans le workspace, et récupère le mot de passe initial sans l’écrire dans les preuves.
7. `scripts/scenarios.py` exécute les quatre expériences et écrit `evidence/COMPLETE` uniquement après succès. Il modifie volontairement dev et pousse des commits ; ne pas lancer contre un environnement partagé.
8. `/usr/bin/python3 scripts/build-report.py` reconstruit le PDF avec la charte du TP7 (XeLaTeX et polices DejaVu requis).

## Livrables

- `report/Rapport_TP8_Kubernetes.pdf` : rapport français, résultats et questions.
- `evidence/` : captures Argo CD, sorties brutes, logs CI et révisions.
- `scripts/` : collecte et génération.
- `.github/workflows/ci.yaml`, `ensah-app/`, `argocd/` : implémentation.

Les captures utilisent une session locale Argo CD ; aucun token, mot de passe ou kubeconfig n’est livré. L’état applicatif sain est vérifié indépendamment du rendu des captures.
