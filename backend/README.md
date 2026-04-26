# DataGP — Backend API

API FastAPI + DuckDB pour les données INSEE des communes de Guadeloupe.

## Stack

| Composant | Technologie |
|-----------|-------------|
| Framework | FastAPI 0.111 |
| Base de données | DuckDB (requêtes SQL sur CSV) |
| Validation | Pydantic v2 |
| Serveur | Uvicorn |

## Structure

```
backend/
├── api/
│   ├── main.py              # App FastAPI + routers
│   ├── routers/
│   │   ├── communes.py      # /communes/*
│   │   ├── demographie.py   # /demographie/*
│   │   ├── chomage.py       # /chomage/*
│   │   ├── emploi.py        # /emploi/*
│   │   ├── immobilier.py    # /immobilier/*
│   │   ├── salaires.py      # /salaires/*
│   │   └── autres.py        # /entreprises /sante-social /stats
│   └── schemas/
│       └── models.py        # Schémas Pydantic
├── db/
│   └── database.py          # Connexion DuckDB + helpers
├── data/                    # CSV sources (INSEE)
├── test_api.py              # Tests rapides
├── requirements.txt
└── Dockerfile
```

## Lancement

### Développement

```bash
cd backend
pip install -r requirements.txt
uvicorn api.main:app --reload
```

→ API disponible sur http://localhost:8000  
→ Documentation Swagger sur http://localhost:8000/docs  
→ Documentation ReDoc sur http://localhost:8000/redoc

### Docker

```bash
# Depuis la racine du projet
docker-compose up --build
```

### Tests

```bash
cd backend
python test_api.py
```

## Endpoints principaux

### Communes
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/communes/` | Liste toutes les communes |
| GET | `/communes/geo` | Communes avec coordonnées (carte) |
| GET | `/communes/{slug}` | Détail d'une commune |
| GET | `/communes/{slug}/stats` | Toutes les stats agrégées |

### Thématiques
| Préfixe | Description |
|---------|-------------|
| `/demographie/` | Population, pyramide des âges, naissances/décès |
| `/chomage/` | Taux de chômage, évolution, classement |
| `/emploi/` | Actifs, salariés, taux d'emploi par genre |
| `/immobilier/` | Prix m², logements, propriétaires/locataires |
| `/salaires/` | Salaires par CSP, évolution du revenu |
| `/entreprises/` | Nombre d'entreprises, créations, évolution |
| `/sante-social/` | CAF, RSA, professionnels de santé |

### Stats globales
| Endpoint | Description |
|----------|-------------|
| `/stats/resume` | Moyennes Guadeloupe |
| `/stats/top-communes` | Top/flop par indicateur |

### Paramètres de recherche par commune
Tous les endpoints `/{ville_slug}` acceptent :
- le nom partiel : `baie-mahault`, `gosier`, `pointe`
- le lien complet : `ville-97103`

## Ajouter des données

Déposer un nouveau CSV dans `data/` et ajouter une vue dans `db/database.py` :

```python
csv_map = {
    "ma_nouvelle_table": "nouveau_fichier.csv",
    ...
}
```

Puis créer le router correspondant dans `api/routers/`.
