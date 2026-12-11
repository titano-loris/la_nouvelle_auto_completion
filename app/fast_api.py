# API web d'auto-complétion

import os
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Query
from pydantic import BaseModel, Field

from app.dico import charger_dictionnaire
from app.trie import Trie

DOSSIER_DATA = Path(__file__).parent.parent / "data"
DICTIONNAIRE_PAR_DEFAUT = "eff_large_wordlist.txt"

#modele pydantic pour "ParametresRecherche"
class ParametresRecherche(BaseModel):
    """Paramètres de la requête, validés par Pydantic avant d'atteindre le trie."""

    query: str = Field(min_length=1, max_length=100, description="Début du terme recherché")
    limit: int = Field(default=4, ge=1, le=50, description="Nombre maximum de résultats")


@lru_cache
def obtenir_trie() -> Trie:
    """Charge le dictionnaire une seule fois (le résultat est mis en cache)."""
    nom_fichier = os.environ.get("DICTIONNAIRE", DICTIONNAIRE_PAR_DEFAUT)
    return charger_dictionnaire(DOSSIER_DATA / nom_fichier)


app = FastAPI(
    title="Service d'auto-complétion",
    description="Renvoie les termes d'un dictionnaire EFF commençant par un préfixe.",
    version="0.1.0",
)

#la route
@app.get("/autocomplete")
def autocomplete(
    parametres: Annotated[ParametresRecherche, Query()],
    trie: Annotated[Trie, Depends(obtenir_trie)],
) -> list[str]:
    """Termes commençant par `query`, triés alphabétiquement, au plus `limit`."""
    return trie.rechercher(parametres.query, limite=parametres.limit)