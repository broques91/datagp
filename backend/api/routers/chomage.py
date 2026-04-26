"""Router /chomage"""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_lien

router = APIRouter(prefix="/chomage", tags=["Chômage"])
YEARS = list(range(2006, 2018))

@router.get("/", summary="Taux de chômage actuels")
def list_chomage():
    rows = query("""
        SELECT ville, "Taux de chômage (2017)"::DOUBLE AS taux_2017,
               "Moyenne France (2017)"::DOUBLE AS moyenne_france_2017
        FROM chomage ORDER BY taux_2017 DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/classement", summary="Classement par taux de chômage")
def classement_chomage():
    rows = query("""
        SELECT ville, "Taux de chômage (2017)"::DOUBLE AS taux,
               "Moyenne France (2017)"::DOUBLE AS moyenne_france
        FROM chomage WHERE "Taux de chômage (2017)" IS NOT NULL ORDER BY taux DESC
    """)
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/{ville_slug}/evolution", summary="Évolution du chômage")
def chomage_evolution(ville_slug: str):
    lien = find_lien("chomage", ville_slug)
    if not lien:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    cols_t = ", ".join([f""""Taux de chômage ({y})"::DOUBLE AS taux_{y}""" for y in YEARS])
    cols_f = ", ".join([f""""Moyenne France ({y})"::DOUBLE AS france_{y}""" for y in YEARS])
    row = query(f"SELECT {cols_t}, {cols_f} FROM chomage WHERE lien = '{lien}' LIMIT 1")
    if not row:
        raise HTTPException(404, "Données introuvables")
    result = [{"annee": y, "taux_commune": row[0].get(f"taux_{y}"), "taux_france": row[0].get(f"france_{y}")} for y in YEARS]
    return {"success": True, "ville": ville_slug, "data": result}
