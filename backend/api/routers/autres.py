"""Routers — entreprises, santé/social, stats globales."""
from fastapi import APIRouter, HTTPException
from db.database import query
from db.search import find_lien, find_row

entreprises_router = APIRouter(prefix="/entreprises", tags=["Entreprises"])
YEARS_ENT = list(range(2005, 2020))

@entreprises_router.get("/", summary="Données entreprises")
def list_entreprises():
    rows = query("""
        SELECT ville, "Nombre d'entreprises"::DOUBLE AS nb_entreprises,
               "Entreprises créées"::DOUBLE AS entreprises_creees
        FROM entreprises ORDER BY nb_entreprises DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}

@entreprises_router.get("/{ville_slug}/evolution", summary="Évolution entreprises")
def evolution_entreprises(ville_slug: str):
    lien = find_lien("entreprises", ville_slug)
    if not lien:
        raise HTTPException(404, "Données introuvables")
    cols_e = ", ".join([f'"{y} (nbre d\'entreprises)"::DOUBLE AS ent_{y}' for y in YEARS_ENT])
    cols_c = ", ".join([f'"{y} (nbre de creations)"::DOUBLE AS cre_{y}' for y in YEARS_ENT])
    row = query(f"SELECT {cols_e}, {cols_c} FROM entreprises WHERE lien = '{lien}' LIMIT 1")
    if not row:
        raise HTTPException(404, "Données introuvables")
    result = [{"annee": y, "nb_entreprises": row[0].get(f"ent_{y}"), "creations": row[0].get(f"cre_{y}")} for y in YEARS_ENT]
    return {"success": True, "ville": ville_slug, "data": result}

sante_router = APIRouter(prefix="/sante-social", tags=["Santé & Social"])

@sante_router.get("/", summary="Données santé/social")
def list_sante():
    rows = query("""
        SELECT ville, "Allocataires CAF"::DOUBLE AS allocataires_caf,
               "Bénéficiaires du RSA"::DOUBLE AS beneficiaires_rsa,
               "Médecins généralistes"::DOUBLE AS medecins,
               "Pharmacies"::DOUBLE AS pharmacies
        FROM sante_social ORDER BY allocataires_caf DESC NULLS LAST
    """)
    return {"success": True, "count": len(rows), "data": rows}

@sante_router.get("/{ville_slug}", summary="Données santé/social d'une commune")
def get_sante(ville_slug: str):
    row = find_row("sante_social", ville_slug)
    if not row:
        raise HTTPException(404, f"Commune '{ville_slug}' introuvable")
    return {"success": True, "data": row}

stats_router = APIRouter(prefix="/stats", tags=["Statistiques globales"])

@stats_router.get("/resume", summary="Résumé statistique Guadeloupe")
def resume_guadeloupe():
    chomage = query("SELECT AVG(\"Taux de chômage (2017)\"::DOUBLE) AS chomage_moyen, MIN(\"Taux de chômage (2017)\"::DOUBLE) AS chomage_min, MAX(\"Taux de chômage (2017)\"::DOUBLE) AS chomage_max FROM chomage")
    immo = query("SELECT AVG(prix_m2::DOUBLE) AS prix_m2_moyen, MIN(prix_m2::DOUBLE) AS prix_m2_min, MAX(prix_m2::DOUBLE) AS prix_m2_max FROM immobilier")
    pop = query("SELECT SUM(\"Population\"::DOUBLE) AS population_totale, COUNT(*) AS nb_communes FROM demographie")
    sal = query("SELECT AVG(\"Revenu mensuel moyen par foyer fiscal\"::DOUBLE) AS revenu_moyen FROM salaires")
    return {"success": True, "data": {
        "chomage": chomage[0] if chomage else {},
        "immobilier": immo[0] if immo else {},
        "population": pop[0] if pop else {},
        "salaires": sal[0] if sal else {},
    }}

@stats_router.get("/top-communes", summary="Top/flop communes")
def top_communes(indicateur: str = "chomage", ordre: str = "desc", limite: int = 5):
    ordre = "DESC" if ordre.lower() == "desc" else "ASC"
    queries = {
        "chomage": f'SELECT ville, "Taux de chômage (2017)"::DOUBLE AS valeur FROM chomage WHERE "Taux de chômage (2017)" IS NOT NULL ORDER BY valeur {ordre} LIMIT {limite}',
        "prix_m2": f'SELECT ville, prix_m2::DOUBLE AS valeur FROM immobilier WHERE prix_m2 IS NOT NULL ORDER BY valeur {ordre} LIMIT {limite}',
        "population": f'SELECT ville, "Population"::DOUBLE AS valeur FROM demographie WHERE "Population" IS NOT NULL ORDER BY valeur {ordre} LIMIT {limite}',
        "revenu": f'SELECT ville, "Revenu mensuel moyen par foyer fiscal"::DOUBLE AS valeur FROM salaires WHERE "Revenu mensuel moyen par foyer fiscal" IS NOT NULL ORDER BY valeur {ordre} LIMIT {limite}',
    }
    if indicateur not in queries:
        raise HTTPException(400, f"Indicateur inconnu : {list(queries.keys())}")
    rows = query(queries[indicateur])
    return {"success": True, "indicateur": indicateur, "data": rows}
