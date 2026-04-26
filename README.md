# DataGP v2

Plateforme de visualisation des données INSEE pour les **32 communes de Guadeloupe**.

Refonte complète du [projet original](https://github.com/broques91/datagp) (Python/Dash) vers une architecture moderne **API + frontend statique**.

![DataGP](https://img.shields.io/badge/stack-FastAPI%20%2B%20DuckDB%20%2B%20Chart.js-blue)
![Communes](https://img.shields.io/badge/communes-32-green)
![Source](https://img.shields.io/badge/source-INSEE-orange)

---

## Architecture

```
datagp/
├── backend/                  # API Python
│   ├── api/
│   │   ├── main.py           # App FastAPI, CORS, health check
│   │   ├── routers/
│   │   │   ├── communes.py   # /communes/*
│   │   │   ├── demographie.py
│   │   │   ├── chomage.py
│   │   │   ├── emploi.py
│   │   │   ├── immobilier.py
│   │   │   ├── salaires.py
│   │   │   └── autres.py     # /entreprises, /sante-social, /stats
│   │   └── schemas/
│   │       └── models.py     # Modèles Pydantic
│   ├── db/
│   │   ├── database.py       # Connexion DuckDB, chargement CSV
│   │   └── search.py         # Recherche de communes par slug
│   ├── data/                 # Fichiers CSV (INSEE)
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── index.html            # SPA — Leaflet + Chart.js
│   └── Dockerfile            # Nginx
│
├── docker-compose.yml
└── README.md
```

## Stack technique

| Composant | v1 (ancien) | v2 (actuel) |
|-----------|-------------|-------------|
| Backend | Dash (monolithique) | **FastAPI** — API REST documentée |
| Base de données | CSV chargés en mémoire Pandas | **DuckDB** — requêtes SQL sur CSV |
| Frontend | Dash + Plotly | **HTML/JS** — Leaflet + Chart.js |
| Carte | Folium (statique) | **Leaflet** — GeoJSON interactif |
| Déploiement | Gunicorn + Heroku | **Docker Compose** |

## Fonctionnalités

**Carte interactive** — Polygones GeoJSON des 32 communes, clic pour sélectionner, highlight de la commune active.

**5 onglets thématiques** par commune :

- **Démographie** — évolution population, pyramide des âges, répartition H/F, ménages
- **Emploi** — courbe chômage (commune vs France), taux par genre et tranche d'âge
- **Immobilier** — prix au m², répartition résidences, propriétaires/locataires
- **Social & Santé** — allocataires CAF/RSA, professionnels de santé
- **CSP** — catégories socioprofessionnelles, niveaux de diplôme

**API REST** auto-documentée :

- `/communes/` — liste et détail des communes
- `/demographie/{commune}/population` — évolution temporelle
- `/chomage/{commune}/evolution` — chômage vs moyenne France
- `/stats/resume` — indicateurs agrégés Guadeloupe
- `/stats/top-communes?indicateur=chomage` — classements
- Documentation Swagger : `http://localhost:8000/docs`

## Lancement

### Docker (recommandé)

```bash
docker compose up --build
```

- Frontend : [http://localhost:3000](http://localhost:3000)
- API : [http://localhost:8000](http://localhost:8000)
- Swagger : [http://localhost:8000/docs](http://localhost:8000/docs)

### Sans Docker

```bash
# Terminal 1 — API
cd backend
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000

# Terminal 2 — Frontend (serveur statique)
cd frontend
python -m http.server 3000
```

## Données

Les fichiers CSV dans `backend/data/` proviennent du scraping INSEE (journaldunet.com) réalisé dans la v1. Les 11 fichiers sources :

| Fichier | Contenu |
|---------|---------|
| `infos.csv` | Coordonnées, population, superficie |
| `demographie.csv` | Population, naissances, décès, évolution |
| `chomage.csv` | Taux de chômage 2006–2017, moyenne France |
| `emploi.csv` | Actifs, chômeurs, taux par genre/âge |
| `immobilier.csv` | Prix m², logements, propriétaires |
| `salaires.csv` | Salaires par CSP, revenu moyen |
| `entreprises.csv` | Nombre et créations d'entreprises |
| `sante_social.csv` | CAF, RSA, professionnels de santé |
| `automobile.csv` | Parc automobile, accidents |
| `csp.csv` | Catégories socioprofessionnelles, diplômes |
| `delinquance.csv` | Statistiques de délinquance |

## Prochaines étapes

- [ ] Mise à jour des données avec les derniers recensements INSEE
- [ ] Ajout de données complémentaires (éducation, tourisme)
- [ ] Mode comparaison multi-communes côté frontend
- [ ] Déploiement cloud (Fly.io / Railway)
- [ ] PWA / responsive mobile

## Auteur

Bastien Roques — [GitHub](https://github.com/broques91)

## Licence

MIT
