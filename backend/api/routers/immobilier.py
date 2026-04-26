"""Router /immobilier"""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_row

router = APIRouter(prefix="/immobilier", tags=["Immobilier"])

@router.get("/", summary="Prix immobilier de toutes les communes")
def list_immobilier():
    rows = query("""
        SELECT ville, prix_m2::DOUBLE AS prix_m2, "Nombre de logements"::DOUBLE AS nb_logements,
               "Maisons"::DOUBLE AS maisons, "Appartements"::DOUBLE AS appartements,
               "Propriétaires"::DOUBLE AS proprietaires, "Locataires"::DOUBLE AS locataires
        FROM immobilier ORDER BY prix_m2 DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/classement-prix", summary="Classement par prix au m²")
def classement_prix():
    rows = query("SELECT ville, prix_m2::DOUBLE AS prix_m2 FROM immobilier WHERE prix_m2 IS NOT NULL ORDER BY prix_m2 DESC")
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/{ville_slug}", summary="Immobilier d'une commune")
def get_immobilier(ville_slug: str):
    row = find_row("immobilier", ville_slug)
    if not row:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    d = row
    d["repartition_type"] = [
        {"label": "Maisons", "value": float(d.get("Maisons") or 0)},
        {"label": "Appartements", "value": float(d.get("Appartements") or 0)},
        {"label": "Autres", "value": float(d.get("Autres types de logements") or 0)},
    ]
    d["repartition_occupation"] = [
        {"label": "Propriétaires", "value": float(d.get("Propriétaires") or 0)},
        {"label": "Locataires", "value": float(d.get("Locataires") or 0)},
    ]
    d["repartition_taille"] = [
        {"label": "Studios", "value": float(d.get("Studios") or 0)},
        {"label": "2 pièces", "value": float(d.get("2 pièces") or 0)},
        {"label": "3 pièces", "value": float(d.get("3 pièces") or 0)},
        {"label": "4 pièces", "value": float(d.get("4 pièces") or 0)},
        {"label": "5 pièces+", "value": float(d.get("5 pièces et plus") or 0)},
    ]
    return {"success": True, "data": d}
