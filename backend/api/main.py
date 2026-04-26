"""
DataGP — API FastAPI
Point d'entrée principal.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers.communes import router as communes_router
from api.routers.demographie import router as demo_router
from api.routers.chomage import router as chomage_router
from api.routers.emploi import router as emploi_router
from api.routers.immobilier import router as immo_router
from api.routers.salaires import router as salaires_router
from api.routers.autres import (
    entreprises_router,
    sante_router,
    stats_router,
)
from db.database import get_con

app = FastAPI(
    title="DataGP API",
    description=(
        "API de données INSEE pour les communes de Guadeloupe.\n\n"
        "Données sources : journaldunet.com / INSEE.\n"
        "Stack : FastAPI + DuckDB."
    ),
    version="2.0.0",
    contact={"name": "DataGP"},
    license_info={"name": "MIT"},
)

# ── CORS (à restreindre en prod) ──────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Mettre l'URL du frontend en prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(communes_router)
app.include_router(demo_router)
app.include_router(chomage_router)
app.include_router(emploi_router)
app.include_router(immo_router)
app.include_router(salaires_router)
app.include_router(entreprises_router)
app.include_router(sante_router)
app.include_router(stats_router)


# ── Startup ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    print("🚀 DataGP API — chargement des données...")
    get_con()
    print("✅ Base de données prête.")


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
def root():
    return {
        "app": "DataGP API",
        "version": "2.0.0",
        "status": "ok",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health():
    try:
        get_con().execute("SELECT 1").fetchone()
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
