"""
Couche base de données — DuckDB
Charge les CSVs au démarrage et expose des helpers de requête.
"""
import os
from pathlib import Path
import duckdb
import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data"

# Connexion en mémoire (persistante le temps du process)
_con: duckdb.DuckDBPyConnection | None = None


def get_con() -> duckdb.DuckDBPyConnection:
    global _con
    if _con is None:
        _con = duckdb.connect()
        _load_all_csvs(_con)
    return _con


def _load_all_csvs(con: duckdb.DuckDBPyConnection) -> None:
    """Charge chaque CSV comme une vue DuckDB."""
    csv_map = {
        "infos":        "infos.csv",
        "demographie":  "demographie.csv",
        "chomage":      "chomage.csv",
        "emploi":       "emploi.csv",
        "immobilier":   "immobilier.csv",
        "salaires":     "salaires.csv",
        "entreprises":  "entreprises.csv",
        "automobile":   "automobile.csv",
        "csp":          "csp.csv",
        "delinquance":  "delinquance.csv",
        "sante_social": "sante_social.csv",
    }
    for table_name, filename in csv_map.items():
        path = DATA_DIR / filename
        if path.exists():
            con.execute(
                f"CREATE OR REPLACE VIEW {table_name} AS "
                f"SELECT * FROM read_csv_auto('{path}', header=true, ignore_errors=true)"
            )
            print(f"  ✓ Vue '{table_name}' chargée ({path.name})")
        else:
            print(f"  ✗ Fichier manquant : {path.name}")


def query(sql: str) -> list[dict]:
    """Exécute une requête SQL et retourne une liste de dicts."""
    con = get_con()
    rel = con.execute(sql)
    cols = [d[0] for d in rel.description]
    return [dict(zip(cols, row)) for row in rel.fetchall()]


def query_df(sql: str) -> pd.DataFrame:
    """Exécute une requête SQL et retourne un DataFrame."""
    con = get_con()
    return con.execute(sql).df()
