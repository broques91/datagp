"""
Schémas Pydantic — validation et sérialisation des réponses API.
"""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel, Field


# ──────────────────────────────────────────────
# Communes
# ──────────────────────────────────────────────

class CommuneBase(BaseModel):
    ville: str
    lien: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    population: Optional[int] = None
    densite: Optional[float] = None
    superficie: Optional[str] = None
    code_postal: Optional[str] = None
    taux_chomage: Optional[str] = None


class CommuneGeo(BaseModel):
    """Format GeoJSON-friendly pour la carte."""
    ville: str
    latitude: float
    longitude: float
    population: Optional[int] = None
    taux_chomage: Optional[str] = None


# ──────────────────────────────────────────────
# Démographie
# ──────────────────────────────────────────────

class DemographieBase(BaseModel):
    ville: str
    population: Optional[float] = None
    densite: Optional[float] = None
    nb_menages: Optional[float] = None
    naissances: Optional[float] = None
    deces: Optional[float] = None
    solde_naturel: Optional[float] = None
    hommes: Optional[float] = None
    femmes: Optional[float] = None
    moins_15: Optional[float] = Field(None, alias="moins_de_15_ans")
    de_15_29: Optional[float] = None
    de_30_44: Optional[float] = None
    de_45_59: Optional[float] = None
    de_60_74: Optional[float] = None
    plus_75: Optional[float] = Field(None, alias="75_ans_et_plus")

    class Config:
        populate_by_name = True


class PopulationEvolution(BaseModel):
    annee: int
    population: float


class NaissancesDecesEvolution(BaseModel):
    annee: int
    naissances: Optional[float] = None
    deces: Optional[float] = None


# ──────────────────────────────────────────────
# Chômage
# ──────────────────────────────────────────────

class ChomageEvolution(BaseModel):
    annee: int
    taux_commune: Optional[float] = None
    taux_france: Optional[float] = None


# ──────────────────────────────────────────────
# Emploi
# ──────────────────────────────────────────────

class EmploiBase(BaseModel):
    ville: str
    actifs_en_emploi: Optional[float] = None
    chomeurs: Optional[float] = None
    inactifs: Optional[float] = None
    salaries: Optional[float] = None
    non_salaries: Optional[float] = None
    cdi_fp: Optional[float] = None
    cdd: Optional[float] = None
    taux_emploi_femmes: Optional[float] = None
    taux_emploi_hommes: Optional[float] = None
    taux_chomage_femmes: Optional[float] = None
    taux_chomage_hommes: Optional[float] = None


# ──────────────────────────────────────────────
# Immobilier
# ──────────────────────────────────────────────

class ImmobilierBase(BaseModel):
    ville: str
    prix_m2: Optional[float] = None
    nb_logements: Optional[float] = None
    residences_principales: Optional[float] = None
    residences_secondaires: Optional[float] = None
    logements_vacants: Optional[float] = None
    maisons: Optional[float] = None
    appartements: Optional[float] = None
    proprietaires: Optional[float] = None
    locataires: Optional[float] = None
    locataires_hlm: Optional[float] = None


# ──────────────────────────────────────────────
# Salaires
# ──────────────────────────────────────────────

class SalairesBase(BaseModel):
    ville: str
    salaire_cadres: Optional[float] = None
    salaire_intermediaires: Optional[float] = None
    salaire_employes: Optional[float] = None
    salaire_ouvriers: Optional[float] = None
    salaire_femmes: Optional[float] = None
    salaire_hommes: Optional[float] = None
    revenu_mensuel_moyen: Optional[float] = None


class SalaireEvolution(BaseModel):
    annee: int
    revenu: Optional[float] = None


# ──────────────────────────────────────────────
# Entreprises
# ──────────────────────────────────────────────

class EntreprisesBase(BaseModel):
    ville: str
    nb_entreprises: Optional[float] = None
    entreprises_creees: Optional[float] = None
    commerces: Optional[float] = None
    services_particuliers: Optional[float] = None


# ──────────────────────────────────────────────
# Santé / Social
# ──────────────────────────────────────────────

class SanteSocialBase(BaseModel):
    ville: str
    allocataires_caf: Optional[float] = None
    beneficiaires_rsa: Optional[float] = None
    medecins_generalistes: Optional[float] = None
    pharmacies: Optional[float] = None
    urgences: Optional[float] = None
    maisons_retraite: Optional[float] = None


# ──────────────────────────────────────────────
# Réponses génériques
# ──────────────────────────────────────────────

class APIResponse(BaseModel):
    success: bool = True
    data: list | dict
    count: Optional[int] = None
