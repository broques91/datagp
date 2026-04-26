"""
Helper de recherche par slug — normalise les noms de communes.
"""
from db.database import query


def find_lien(table: str, slug: str) -> str | None:
    """
    Cherche le lien d'une commune dans une table donnée.
    Essaie plusieurs stratégies de matching.
    """
    slug_lower = slug.lower().strip()

    # Stratégie 1 : le slug est dans le lien (ex: "baie-mahault" dans "/management/ville/baie-mahault/...")
    rows = query(f"""
        SELECT lien FROM {table}
        WHERE lower(lien) LIKE '%{slug_lower}%'
        LIMIT 1
    """)
    if rows:
        return rows[0]["lien"]

    # Stratégie 2 : le slug correspond au début du nom de ville (sans le code postal)
    # Ex: "baie-mahault" matche "Baie-Mahault (97122)"
    rows = query(f"""
        SELECT lien FROM {table}
        WHERE lower(
            regexp_replace(
                split_part(ville, '(', 1),
                '\\s+', '-', 'g'
            )
        ) LIKE '%{slug_lower}%'
        LIMIT 1
    """)
    if rows:
        return rows[0]["lien"]

    # Stratégie 3 : recherche par mots-clés dans le nom de ville
    keywords = slug_lower.replace("-", "%")
    rows = query(f"""
        SELECT lien FROM {table}
        WHERE lower(ville) LIKE '%{keywords}%'
        LIMIT 1
    """)
    if rows:
        return rows[0]["lien"]

    return None


def find_row(table: str, slug: str, cols: str = "*") -> dict | None:
    """Cherche une ligne complète."""
    lien = find_lien(table, slug)
    if not lien:
        return None
    rows = query(f"SELECT {cols} FROM {table} WHERE lien = '{lien}' LIMIT 1")
    return rows[0] if rows else None
