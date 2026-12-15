#!/usr/bin/python3
from pathlib import Path
import subprocess,json,hashlib
from code_style import latex
R=Path(__file__).resolve().parents[1];D=R/'report';E=R/'evidence'
def esc(s):
 return ''.join({'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}'}.get(c,c) for c in str(s))
p=D/'cover.tex';s=p.read_text().replace('TP 07','TP 08').replace('Packaging Helm\\par et sécurité','CI/CD\\par et GitOps').replace('Helm · RBAC · Pod Security\\par NetworkPolicy · Gateway API','GitHub Actions · GHCR · Helm\\par Argo CD · Auto-réparation').replace('13 décembre 2026','15 décembre 2026');p.write_text(s)
p=D/'preamble.tex';p.write_text(p.read_text().replace('TP 07','TP 08').replace('TP7 Kubernetes — Packaging Helm','TP8 Kubernetes — CI/CD et GitOps'))
a=[r'\input{preamble.tex}\begin{document}\input{cover.tex}\hypersetup{pageanchor=true}\setcounter{page}{2}\tableofcontents']
def page(t):a.append(r'\clearpage\tagline{TP 08 / CI/CD et GitOps}\section{'+esc(t)+'}')
def text(s):a.append(esc(s)+'\n')
def source(f):a.append(latex((R/f).read_text(),'yaml',True))
def evidence(f,lines=24):
 if (E/f).exists():
  a.append(latex('\n'.join((E/f).read_text().splitlines()[:lines]),'transcript',True));text('Source : evidence/'+f)
def shot(n):
 if (E/(n+'.png')).exists():a.append(r'\shot{../evidence/'+n+r'.png}{'+esc('Capture réelle Argo CD : '+n)+r'}{110mm}')
page('Objectifs et environnement')
text('Automatiser les changements de code depuis GitHub jusqu’au cluster. Git conserve la version désirée ; GitHub Actions teste et publie une image, puis Argo CD réconcilie les ressources Kubernetes à partir du chart Helm.')
text('Machine de 7,5 Gio de RAM : réutilisation du cluster kind tp7-k8s à un nœud. Les clusters TP6 et my-lovely-cluster sont arrêtés. Le namespace dev est transféré de Helm à Argo CD ; les Secrets, volumes et le contrôleur Envoy existants sont conservés. Argo CD v3.6.6 est installé dans argocd.')
evidence('nodes.txt',8)
text('Dépôt public : https://github.com/moadabdou/k8s-tp-moad. Les captures sont issues du navigateur connecté à Argo CD ; les extraits de commandes correspondent aux fichiers bruts du dossier evidence. Aucun secret ni kubeconfig n’est inclus.')
page('Architecture et organisation')
a.append(latex('''api/                       # Flask, Dockerfile, test de santé
.github/workflows/ci.yaml   # test, build, publication, commit
ensah-app/                 # chart et values dev/prod
argocd/app-dev.yaml         # synchronisation automatique
argocd/app-prod.yaml        # synchronisation manuelle
scripts/                   # expériences, captures, rapport
evidence/                  # sorties et captures réelles
''','shell'))
text('Chaîne : push API → test pytest → image GHCR étiquetée SHA → commit du tag dans values-dev.yaml → lecture du dépôt par Argo CD → rendu Helm → mise à jour Kubernetes. Le filtre api/** évite une boucle CI lors du commit des valeurs par le robot.')
text('Le chart conserve les trois tiers du TP7 : frontend NGINX, API Flask et PostgreSQL, avec Gateway API, restrictions réseau et conteneurs durcis. Le Secret db-cred reste créé hors Git. releaseName app-dev conserve les noms attendus par les sélecteurs et les politiques réseau.')
page('Partie A — Pipeline CI')
source('.github/workflows/ci.yaml')
page('Partie A — Tests et publication')
source('api/test_app.py')
text('Le test s’exécute avant le build. Un échec interrompt le job : aucune nouvelle image ni modification du tag ne peut être publiée par les étapes suivantes. Les images sont identifiées par le SHA complet ; le commit du robot relie les valeurs Helm à cette version de code.')
evidence('gateway-health.txt',4)
evidence('gateway-database.json',4)
text('Le téléchargement anonyme de l’image par Kubernetes a réussi sans imagePullSecret. GITHUB_TOKEN est utilisé uniquement dans le runner GitHub pour publier l’image et écrire dans le dépôt ; aucun identifiant du cluster n’est transmis à GitHub.')
page('Parties B et C — Argo CD')
source('argocd/app-dev.yaml')
text('L’installation Helm app-dev a été désinstallée avant la prise de contrôle. Le Secret et le PVC ont été conservés. Argo CD est configuré avec une réconciliation de 30 secondes pour le lab. Le lab adapte la santé de la Gateway à sa condition Accepted : kind ne fournit pas d’adresse LoadBalancer. La disponibilité réelle du proxy est vérifiée séparément par des requêtes HTTP /api/health et /api/visites. Les probes des workloads restent contrôlées normalement. L’interface est accessible uniquement par port-forward local ; le mode HTTP interne sert à la capture via ce tunnel.')
shot('baseline')
for n,title,description in [
 ('scenario1-continuous','Scénario 1 — Déploiement continu','Le message de /api/health est modifié en ok - TP8 GitOps, puis poussé. GitHub Actions construit une image SHA, le robot modifie les valeurs et Argo CD déploie le nouveau Pod. La réponse HTTP est vérifiée dans le conteneur.'),
 ('scenario2-selfheal','Scénario 2 — Auto-réparation','La commande kubectl scale demande cinq réplicas. Le manifeste Git en déclare un ; Argo CD restaure cette valeur sans modification manuelle du Deployment.'),
 ('scenario3-recreated','Scénario 3 — Service supprimé','Le Service app-dev-api est supprimé manuellement. Argo CD le recrée. Les UID avant et après sont comparés pour prouver la création d’un nouvel objet.'),
 ('scenario4-degraded','Scénario 4 — Erreur et état Degraded','Le port des probes devient 9999 dans Git. Le nouveau Pod échoue aux probes. Le déploiement est observé jusqu’à son état Degraded, puis le commit fautif est annulé par git revert.'),
 ('scenario4-recovered','Scénario 4 — Retour à la version saine','Le revert est poussé dans Git ; Argo CD applique la correction et revient à Synced / Healthy. Le rollback passe par Git, ce qui conserve la trace de l’erreur et de son annulation.')]:
 page(title);text(description);shot(n)
 if n=='scenario1-continuous':evidence('scenario1-health.txt',12)
 if n=='scenario2-selfheal':evidence('scenario2-scale.txt',8)
 if n=='scenario3-recreated':evidence('scenario3-uids.json',8)
 if n=='scenario4-recovered':evidence('scenario4-revert.txt',12)
page('Questions — Modèles et versions')
text('1. Push ou pull ? Dans le modèle push, la CI appelle l’API Kubernetes et doit recevoir des droits sur le cluster. Dans GitOps pull, Argo CD fonctionne à l’intérieur du cluster, lit Git et applique l’état désiré avec ses propres permissions. GitHub n’a donc besoin d’aucun kubeconfig du cluster.')
text('2. Pourquoi le SHA ? Il identifie précisément le code construit et permet de retrouver une version, comparer les environnements et revenir à une image déterminée. latest est un nom mutable : deux Pods peuvent exécuter des versions différentes sous le même tag. Pour une immutabilité stricte, on peut également référencer le digest de l’image.')
page('Questions — Secrets et promotion')
text('3. Secrets dans un dépôt public : ne jamais enregistrer les valeurs en clair ni simplement encodées en base64. Employer un gestionnaire externe avec External Secrets, ou des fichiers chiffrés avec SOPS/Sealed Secrets et conserver les clés de déchiffrement hors Git. Dans ce lab, le chart référence uniquement le Secret db-cred préexistant dans chaque namespace.')
text('4. Promotion dev → prod : garder des valeurs séparées, ouvrir une PR qui copie le SHA validé en dev dans values-prod.yaml, faire relire les changements et les résultats de tests, puis fusionner. La production utilise une Application distincte sans synchronisation automatique ; un opérateur déclenche ensuite Sync.')
source('argocd/app-prod.yaml')
page('Bilan, limites et reproduction')
text('Les quatre scénarios sont entièrement validés.' if (E/'COMPLETE').exists() else 'Séance en cours : consulter les fichiers de preuves et ne pas considérer les scénarios absents comme validés.')
text('Les sorties brutes, captures et révisions Git permettent de relier le code, le pipeline et l’état Kubernetes. Les scripts ciblent explicitement kind-tp7-k8s. Les scénarios introduisent volontairement une dérive et une mauvaise probe ; ils sont destinés exclusivement au namespace dev du laboratoire.')
text('Documentation : https://argo-cd.readthedocs.io/en/stable/user-guide/helm/ et https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/. Sujet : TP 8 Kubernetes, CI/CD et GitOps, ENSAH 2026/2027.')
a.append(r'\end{document}');(D/'Rapport_TP8_Kubernetes.tex').write_text('\n'.join(a))
for _ in range(2):
 p=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','Rapport_TP8_Kubernetes.tex'],cwd=D,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError(p.stdout.decode()[-4000:])
print(D/'Rapport_TP8_Kubernetes.pdf')
