"""Router /emploi"""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_lien, find_row

router = APIRouter(prefix="/emploi", tags=["Emploi"])

@router.get("/", summary="Données emploi de toutes les communes")
def list_emploi():
    rows = query("""
        SELECT ville, "Actifs en emploi"::DOUBLE AS actifs_en_emploi, "Chômeurs"::DOUBLE AS chomeurs,
               "Inactifs"::DOUBLE AS inactifs, "Salariés"::DOUBLE AS salaries,
               "Taux d'emploi femmes (%)"::DOUBLE AS taux_emploi_femmes,
               "Taux d'emploi hommes (%)"::DOUBLE AS taux_emploi_hommes
        FROM emploi ORDER BY actifs_en_emploi DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}

@router.get("/{ville_slug}", summary="Données emploi d'une commune")
def get_emploi(ville_slug: str):
    row = find_row("emploi", ville_slug)
    if not row:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    return {"success": True, "data": row}

@router.get("/{ville_slug}/repartition", summary="Répartition emploi")
def repartition_emploi(ville_slug: str):
    row = find_row("emploi", ville_slug)
    if not row:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    pie = [
        {"label": "CDI / Fonction publique", "value": float(row.get("CDI et fonction publique") or 0)},
        {"label": "CDD", "value": float(row.get("CDD") or 0)},
        {"label": "Emplois aidés", "value": float(row.get("Emplois aidés") or 0)},
        {"label": "Intérimaires", "value": float(row.get("Intérimaires") or 0)},
        {"label": "Non-salariés", "value": float(row.get("Non-salariés") or 0)},
        {"label": "Chômeurs", "value": float(row.get("Chômeurs") or 0)},
        {"label": "Inactifs", "value": float(row.get("Inactifs") or 0)},
    ]
    return {"success": True, "ville": ville_slug, "data": pie}
