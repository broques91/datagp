"""
Tests rapides des endpoints — exécuter avec :
    cd backend && python test_api.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test(label: str, path: str, expected_status: int = 200):
    resp = client.get(path)
    status = "✅" if resp.status_code == expected_status else "❌"
    print(f"{status} [{resp.status_code}] {label}")
    if resp.status_code != expected_status:
        print(f"   → {resp.text[:200]}")
    return resp


if __name__ == "__main__":
    print("\n── DataGP API Tests ──────────────────────────\n")

    test("Health check",                   "/health")
    test("Liste communes",                 "/communes/")
    test("Communes geo",                   "/communes/geo")
    test("Résumé Guadeloupe",              "/stats/resume")
    test("Top communes chômage",           "/stats/top-communes?indicateur=chomage")
    test("Top communes prix m²",           "/stats/top-communes?indicateur=prix_m2")
    test("Liste démographie",              "/demographie/")
    test("Liste chômage",                  "/chomage/")
    test("Classement chômage",             "/chomage/classement")
    test("Liste emploi",                   "/emploi/")
    test("Liste immobilier",               "/immobilier/")
    test("Classement prix m²",             "/immobilier/classement-prix")
    test("Liste salaires",                 "/salaires/")
    test("Comparaison salaires",           "/salaires/comparaison")
    test("Liste entreprises",              "/entreprises/")
    test("Liste santé/social",             "/sante-social/")

    # Tests par commune (avec les données disponibles)
    test("Commune par slug",               "/communes/baie-mahault")
    test("Stats commune",                  "/communes/baie-mahault/stats")
    test("Évolution population",           "/demographie/baie-mahault/population")
    test("Évolution chômage",              "/chomage/baie-mahault/evolution")
    test("Emploi commune",                 "/emploi/baie-mahault")
    test("Immobilier commune",             "/immobilier/baie-mahault")
    test("Évolution salaire",              "/salaires/baie-mahault/evolution")

    # 404 attendu
    test("Commune inexistante (404)",      "/communes/ville-inexistante", 404)

    print("\n─────────────────────────────────────────────\n")
