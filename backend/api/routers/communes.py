"""
Router /communes — liste et détail des communes.
"""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_lien, find_row

router = APIRouter(prefix="/communes", tags=["Communes"])


@router.get("/", summary="Liste toutes les communes")
def list_communes():
    rows = query("""
        SELECT
            ville,
            lien,
            "Latitude"::DOUBLE       AS latitude,
            "Longitude"::DOUBLE      AS longitude,
            "Code postal (CP)"       AS code_postal,
            "Population (2018)"      AS population_raw,
            "Densité de population (2018)" AS densite_raw,
            "Taux de chômage (2017)" AS taux_chomage,
            "Superficie (surface)"   AS superficie
        FROM infos
        ORDER BY ville
    """)
    return {"success": True, "count": len(rows), "data": rows}


@router.get("/geo", summary="Communes avec coordonnées pour la carte")
def communes_geo():
    rows = query("""
        SELECT
            ville,
            "Latitude"::DOUBLE  AS latitude,
            "Longitude"::DOUBLE AS longitude,
            "Population (2018)" AS population_raw,
            "Taux de chômage (2017)" AS taux_chomage
        FROM infos
        WHERE "Latitude" IS NOT NULL
          AND "Longitude" IS NOT NULL
        ORDER BY ville
    """)
    return {"success": True, "count": len(rows), "data": rows}


@router.get("/{ville_slug}", summary="Détail d'une commune")
def get_commune(ville_slug: str):
    row = find_row("infos", ville_slug)
    if not row:
        raise HTTPException(status_code=404, detail=f"Commune '{ville_slug}' introuvable")
    return {"success": True, "data": row}


@router.get("/{ville_slug}/stats", summary="Toutes les stats d'une commune")
def get_commune_stats(ville_slug: str):
    lien = find_lien("infos", ville_slug)
    if not lien:
        raise HTTPException(status_code=404, detail=f"Commune '{ville_slug}' introuvable")

    def fetch(table: str) -> dict | None:
        rows = query(f"SELECT * FROM {table} WHERE lien = '{lien}' LIMIT 1")
        return rows[0] if rows else None

    return {
        "success": True,
        "data": {
            "infos":        fetch("infos"),
            "demographie":  fetch("demographie"),
            "emploi":       fetch("emploi"),
            "immobilier":   fetch("immobilier"),
            "salaires":     fetch("salaires"),
            "entreprises":  fetch("entreprises"),
            "chomage":      fetch("chomage"),
            "sante_social": fetch("sante_social"),
            "automobile":   fetch("automobile"),
            "csp":          fetch("csp"),
            "delinquance":  fetch("delinquance"),
        },
    }
