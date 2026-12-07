# mairie-link-monitor — version locale

Repère, pour un ou plusieurs départements, les sites de mairies qui contiennent un lien vers
`https://vosquestions.ecologie-territoires.gouv.fr`. Cette branche ne contient que **le code source de la version locale** :
l'application web tourne sur le poste, **sans mot de passe** et **sans accès depuis le réseau** (elle n'écoute que sur
`localhost`). Aucun compte en ligne, aucune base de données.

## Utiliser le programme

### Option 1 : l'application `.exe`
1. Construire l'exécutable (une fois, sur un poste Windows avec Python 3.11+) : double-cliquer sur `build_exe.bat`.
   Le fichier `dist\mairie-link-monitor.exe` est créé ; il est autonome et peut être copié sur un autre poste Windows.
2. Double-cliquer sur `mairie-link-monitor.exe` : l'application web s'ouvre dans le navigateur
   (`http://localhost:8080`). La fenêtre de commandes reste ouverte pendant l'utilisation : la fermer arrête le programme.
3. Les fichiers de travail sont écrits **à côté du `.exe`** : `config.toml`, `data\`, `reports\`, `resultats\`.
   Renseignez votre e-mail dans `config.toml` (clé `contact`) : il est ajouté à l'identité des requêtes, par politesse.

Remarques : le premier démarrage est lent (le fichier se décompresse) ; l'exécutable n'est pas signé, Windows ou
l'antivirus peut demander une confirmation ; construisez-le sur un poste Windows (PyInstaller ne produit pas de `.exe`
depuis Linux ou macOS : `build_exe.sh` y produit un binaire équivalent pour le système local).

### Option 2 : depuis les sources
```powershell
py -3 -m pip install -r requirements.txt
py -3 src\mairie_link_monitor.py web --ouvrir      # application web
py -3 src\mairie_link_monitor.py run --dept 60 80  # ou en ligne de commande, sans interface
```
`lancer_web.bat` (Windows) et `lancer_web.sh` (Linux, macOS) font la même chose en installant les modules manquants.

## Réseau d'entreprise : renseigner le proxy
Si l'analyse échoue dès le départ avec « COG indisponible » et `WinError 10061` (ou « connexion refusée »), le poste n'a pas
d'accès direct à Internet : il faut passer par le proxy de l'organisme, celui que le navigateur utilise. Dans `config.toml`
(à côté du `.exe`), ajoutez ou complétez la ligne :
```toml
proxy = "http://proxy.exemple.fr:8080"
```
puis relancez le programme. Avec identifiant : `http://identifiant:motdepasse@proxy.exemple.fr:8080` (le mot de passe est
écrit en clair dans le fichier). Pour trouver l'adresse : paramètres Windows, réseau, proxy (ou, dans l'invite de commandes,
`netsh winhttp show proxy`). Le proxy est utilisé pour le téléchargement des communes et pour l'exploration des sites.
Un proxy qui authentifie automatiquement avec la session Windows n'est pas pris en charge ; les variables d'environnement
`HTTPS_PROXY` / `HTTP_PROXY` fonctionnent aussi, sans modifier le fichier.

## L'application web
Menu : **Accueil** (chiffres clés, tableau par département, nouveaux liens, tableau de toutes les communes avec leur lien,
export CSV), **Analyse** (choix des départements, reprise), **Suivi** (avancement en direct, arrêt), **Rapports**,
**Résultats**, **Historique**. Une seule analyse à la fois.

Réglages d'exploration par défaut : 500 pages par site, 5 niveaux, 900 s par site, délai adaptatif d'**au moins 1 s** entre
deux requêtes au même site (une valeur plus basse dans `config.toml` est relevée à 1 s au lancement), 4 requêtes simultanées au plus par adresse IP, `robots.txt` respecté, protection contre les
redirections vers des adresses internes. Tout se règle dans `config.toml` (créé au premier lancement).

## Contenu de la branche
```
src/                          le programme (src/templates : pages de l'interface)
public/static/                interface DSFR et script de suivi, tout est local
requirements.txt              httpx, selectolax, Jinja2
mairie-link-monitor.spec      configuration PyInstaller du .exe
build_exe.bat / build_exe.sh  construction de l'exécutable
lancer_web.bat / .sh          lancement depuis les sources
```
Les tests automatiques et la version en ligne (Vercel, GitHub Actions, Postgres) ne sont pas dans cette branche.

## Copier cette branche vers GitLab (cette branche seulement)
La branche `local` n'a **aucun historique commun** avec les autres branches du dépôt : en ne poussant qu'elle, rien d'autre
n'est copié.
```sh
git clone --single-branch --branch local https://github.com/Neutralesc/Mairie-link-monitor.git mlm-local
cd mlm-local
git remote add gitlab <adresse-du-projet-gitlab>
git push -u gitlab local:main        # ou local:local pour garder le nom de branche
git remote remove origin             # facultatif : ne garder que GitLab
```
