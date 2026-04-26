"""
Router /demographie
"""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_lien

router = APIRouter(prefix="/demographie", tags=["Démographie"])

YEARS = list(range(2006, 2019))
BIRTH_YEARS = list(range(1999, 2019))


@router.get("/", summary="Démographie de toutes les communes")
def list_demographie():
    rows = query("""
        SELECT
            ville,
            "Population"::DOUBLE            AS population,
            "Densité de population"::DOUBLE AS densite,
            "Nombre de ménages"::DOUBLE     AS nb_menages,
            "Naissances"::DOUBLE            AS naissances,
            "Décès"::DOUBLE                 AS deces,
            "Solde naturel"::DOUBLE         AS solde_naturel,
            "Hommes"::DOUBLE                AS hommes,
            "Femmes"::DOUBLE                AS femmes
        FROM demographie
        ORDER BY population DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}


@router.get("/{ville_slug}/population", summary="Évolution de la population")
def population_evolution(ville_slug: str):
    lien = find_lien("demographie", ville_slug)
    if not lien:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    cols = ", ".join([f""""Nombre d'habitants ({y})"::DOUBLE AS pop_{y}""" for y in YEARS])
    row = query(f"SELECT {cols} FROM demographie WHERE lien = '{lien}' LIMIT 1")
    if not row:
        raise HTTPException(404, "Données introuvables")
    result = [
        {"annee": y, "population": row[0].get(f"pop_{y}")}
        for y in YEARS if row[0].get(f"pop_{y}") is not None
    ]
    return {"success": True, "ville": ville_slug, "data": result}


@router.get("/{ville_slug}/naissances-deces", summary="Évolution naissances et décès")
def naissances_deces(ville_slug: str):
    lien = find_lien("demographie", ville_slug)
    if not lien:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    cols_n = ", ".join([f""""Nombre de naissances ({y})"::DOUBLE AS n_{y}""" for y in BIRTH_YEARS])
    cols_d = ", ".join([f""""Nombre de décès ({y})"::DOUBLE AS d_{y}""" for y in BIRTH_YEARS])
    row = query(f"SELECT {cols_n}, {cols_d} FROM demographie WHERE lien = '{lien}' LIMIT 1")
    if not row:
        raise HTTPException(404, "Données introuvables")
    result = [{"annee": y, "naissances": row[0].get(f"n_{y}"), "deces": row[0].get(f"d_{y}")} for y in BIRTH_YEARS]
    return {"success": True, "ville": ville_slug, "data": result}


@router.get("/{ville_slug}/pyramide", summary="Pyramide des âges")
def pyramide_ages(ville_slug: str):
    lien = find_lien("demographie", ville_slug)
    if not lien:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    row = query(f"""
        SELECT
            "Moins de 15 ans"::DOUBLE AS moins_15, "15 - 29 ans"::DOUBLE AS de_15_29,
            "30 - 44 ans"::DOUBLE AS de_30_44, "45 - 59 ans"::DOUBLE AS de_45_59,
            "60 - 74 ans"::DOUBLE AS de_60_74, "75 ans et plus"::DOUBLE AS plus_75,
            "Hommes"::DOUBLE AS hommes, "Femmes"::DOUBLE AS femmes
        FROM demographie WHERE lien = '{lien}' LIMIT 1
    """)
    if not row:
        raise HTTPException(404, "Données introuvables")
    return {"success": True, "ville": ville_slug, "data": row[0]}
