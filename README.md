# Mairie Link Monitor

[![tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)

**Un robot d'exploration qui repère, commune par commune, quels sites de mairies renvoient vers le portail public
[Vos questions](https://vosquestions.ecologie-territoires.gouv.fr), et une application web qui publie les résultats.**

[Voir l'application en ligne](https://mairie-link-monitor.vercel.app) · [Guide d'utilisation](docs/GUIDE.md) · [Déploiement](docs/equipe-mlm/DEPLOIEMENT.md)

![Chiffres clés de l'application : départements, communes, liens trouvés](docs/images/resultats.png)

*In short: an asyncio crawler that checks French town hall websites for links to a public information portal, with a
web dashboard, change history and CSV exports.*

## Le problème

Savoir quelles communes relaient un portail demandait d'ouvrir leurs sites un par un. L'outil automatise cette veille :
au 25 décembre 2026, il suit **3 299 communes dans 11 départements** et y a trouvé **112 communes avec un lien**.

C'est une initiative personnelle, fondée uniquement sur des données et des pages publiques. Ce n'est pas un service
officiel de l'État.

## Ce que fait l'outil

- **Inventaire** des communes et de leurs sites à partir des données ouvertes de l'INSEE et de la DILA.
- **Exploration** des sites avec asyncio, sur plusieurs processus, avec reprise après interruption.
- **Détection** des liens classiques, mais aussi de ceux placés dans des scripts, des attributs ou des redirections.
- **Historique** : liens nouveaux, déplacés ou disparus depuis le contrôle précédent.
- **Diagnostic** : chaque site illisible est signalé avec sa cause. L'outil distingue « aucun lien » de « non vérifiable ».
- **Publication** : tableau de bord web, comptes rendus par département et exports CSV.

## Architecture

```mermaid
flowchart LR
    U[Navigateur] --> V[Application web<br/>Vercel]
    V -- lance l'analyse --> G[Robot d'exploration<br/>GitHub Actions]
    G -- explore --> M[Sites des mairies]
    G -- publie --> P[(PostgreSQL<br/>Neon)]
    V -- lit --> P
```

L'exploration dure trop longtemps pour une fonction serverless : elle tourne donc dans GitHub Actions, et Vercel ne sert
que l'interface. En local, la même application fonctionne sans base de données, avec des fichiers CSV et SQLite.

| Domaine | Choix |
|---|---|
| Exploration | Python, asyncio, httpx, selectolax |
| Web | WSGI, Jinja2, Système de Design de l'État (DSFR) |
| Données | PostgreSQL en ligne, SQLite et CSV en local |
| Exécution | GitHub Actions, Vercel |

## Une exploration respectueuse des sites

- `robots.txt` est lu et respecté (RFC 9309).
- Au moins une seconde sépare deux requêtes vers un même site.
- Le robot s'identifie et ralentit quand un serveur répond 429 ou 503.

## Démarrage rapide

```bash
git clone https://github.com/Neutralesc/Mairie-link-monitor.git
cd Mairie-link-monitor
pip install -r requirements.txt
python src/mairie_link_monitor.py web      # http://localhost:8080
```

Sous Windows, `lancer_web.bat` ouvre la même application. Les réglages et les commandes sont dans le [guide](docs/GUIDE.md).

## Tests

```bash
python -m unittest discover -s tests
```

Plus de 750 tests, lancés à chaque pull request. Ceux qui utilisent PostgreSQL demandent la variable
`MLM_TEST_DATABASE_URL` ; sans elle, ils sont ignorés.

## Limites connues

- Les liens ajoutés par JavaScript après le chargement de la page ne sont pas vus.
- Certains sites bloquent les robots : ils sont classés « à vérifier » ou « non analysables ».

## Développement assisté par IA

Le code est écrit en grande partie avec Claude Code, par une équipe d'agents spécialisés (backend, frontend, fiabilité,
accessibilité, tests). Je définis le besoin, j'arbitre les choix et je valide les fusions. L'organisation de ces agents
est documentée dans [docs/equipe-mlm](docs/equipe-mlm/ARCHITECTURE.md).

## Auteur

Alexandre Charlon, ingénieur logiciel, IA et systèmes embarqués, Marseille.
