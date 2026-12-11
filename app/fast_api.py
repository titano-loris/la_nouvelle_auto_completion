#requetes API 

import os
from pathlib import Path

from fastapi import FastAPI, Query

from app.dico import charger_dictionnaire

DATA = Path(__file__).parent.parent / "data"
trie = charger_dictionnaire(DATA / os.environ.get("DICTIONNAIRE", "eff_large_wordlist.txt"))

app = FastAPI(title="Auto-complétion")

# Pydantic assure la validation des paramètres via FastAPI
@app.get("/autocomplete")
def autocomplete(
    query: str = Query(min_length=1, max_length=100),
    limit: int = Query(4, ge=1, le=50),
) -> list[str]:
    return trie.rechercher(query, limit)