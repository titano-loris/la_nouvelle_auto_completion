#Tests d'intégration pour vérifier que le code marche avec les vraies données de l'exercise.

"""Tests d'intégration sur les vrais dictionnaires EFF du dossier data/."""

from pathlib import Path

import pytest

from app.dico import charger_dictionnaire
from app.normalisation import normaliser

DOSSIER_DATA = Path(__file__).parent.parent / "data"

FICHIERS_EFF = [
    "eff_large_wordlist.txt",
    "gameofthrones_8k-2018.txt",
    "memory-alpha_8k_2018.txt",
    "starwars_8k_2018.txt",
    "harrypotter_8k_3column-txt.txt",
]


@pytest.mark.parametrize("nom_fichier", FICHIERS_EFF)
def test_dictionnaire_reel(nom_fichier):
    chemin = DOSSIER_DATA / nom_fichier
    if not chemin.exists():
        pytest.skip(f"{nom_fichier} absent du dossier data/")

    trie = charger_dictionnaire(chemin)
    resultats = trie.rechercher("a", limite=10)

    assert resultats, "aucun terme commençant par 'a'"
    assert resultats == sorted(resultats, key=normaliser), "ordre alphabétique non respecté"
    for terme in resultats:
        assert not terme[0].isdigit(), f"numéro de dés resté dans le terme : {terme!r}"
        assert "\t" not in terme, f"tabulation restée dans le terme : {terme!r}"
    # Les phrases d'en-tête ne doivent jamais devenir des termes
    assert trie.rechercher("this wordlist") == []
    assert trie.rechercher("the list was created") == []