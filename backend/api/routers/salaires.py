"""Router /salaires"""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_lien, find_row

router = APIRouter(prefix="/salaires", tags=["Salaires"])
YEARS = list(range(2006, 2018))

@router.get("/", summary="Salaires de toutes les communes")
def list_salaires():
    rows = query("""
        SELECT ville, "Salaire moyen des cadres"::DOUBLE AS salaire_cadres,
               "Salaire moyen des employés"::DOUBLE AS salaire_employes,
               "Salaire moyen des ouvriers"::DOUBLE AS salaire_ouvriers,
               "Revenu mensuel moyen par foyer fiscal"::DOUBLE AS revenu_mensuel_moyen
        FROM salaires ORDER BY revenu_mensuel_moyen DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/comparaison", summary="Comparaison des salaires")
def comparaison_salaires():
    rows = query("""
        SELECT ville, "Salaire moyen des cadres"::DOUBLE AS cadres,
               "Salaire moyen des employés"::DOUBLE AS employes,
               "Salaire moyen des ouvriers"::DOUBLE AS ouvriers,
               "Salaire moyen des femmes"::DOUBLE AS femmes,
               "Salaire moyen des hommes"::DOUBLE AS hommes,
               "Revenu mensuel moyen par foyer fiscal"::DOUBLE AS revenu_moyen
        FROM salaires WHERE "Revenu mensuel moyen par foyer fiscal" IS NOT NULL ORDER BY revenu_moyen DESC
    """)
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/{ville_slug}", summary="Salaires d'une commune")
def get_salaires(ville_slug: str):
    row = find_row("salaires", ville_slug)
    if not row:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    return {"success": True, "data": row}

@router.get("/{ville_slug}/evolution", summary="Évolution du revenu moyen")
def salaire_evolution(ville_slug: str):
    lien = find_lien("salaires", ville_slug)
    if not lien:
        raise HTTPException(404, "Données introuvables")
    cols = ", ".join([f'"{y}"::DOUBLE AS rev_{y}' for y in YEARS])
    row = query(f"SELECT {cols} FROM salaires WHERE lien = '{lien}' LIMIT 1")
    if not row:
        raise HTTPException(404, "Données introuvables")
    result = [{"annee": y, "revenu": row[0].get(f"rev_{y}")} for y in YEARS if row[0].get(f"rev_{y}") is not None]
    return {"success": True, "ville": ville_slug, "data": result}
