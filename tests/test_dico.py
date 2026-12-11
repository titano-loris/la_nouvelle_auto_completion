from pathlib import Path

import pytest

from app.dico import charger_dictionnaire, extraire_terme

DATA = Path(__file__).parent.parent / "data"


@pytest.mark.parametrize(
    ("ligne", "terme"),
    [
        ("11111\tabacus", "abacus"),  # eff_large_wordlist
        ("1-1-1 aided", "aided"),  # listes thématiques 
        ("2-6-10 death star", "death star"),
        ("A Star Wars-inspired Wordlist", None),  # en-tête
        ("", None),
    ],
)
def test_extraire_terme(ligne, terme):
    assert extraire_terme(ligne) == terme


def test_fichier_mac_roman(tmp_path):
    fichier = tmp_path / "dico.txt"
    fichier.write_bytes(b"FANDOM\xd5s wordlist\r\r1-1-1 limited\r1-1-2 pardon\r")
    assert charger_dictionnaire(fichier).rechercher("") == ["limited", "pardon"]

""" sorted(DATA.glob("*.txt")) liste tous les fichiers .txt du dossier data/.
    ids=lambda f: f.name affiche le nom du fichier dans le rapport de pytest, 
    plutôt que son chemin complet.
"""
@pytest.mark.parametrize("fichier", sorted(DATA.glob("*.txt")), ids=lambda f: f.name)
def test_vrais_dictionnaires(fichier):
    resultats = charger_dictionnaire(fichier).rechercher("a", limite=10)
    assert len(resultats) == 10
    assert all(terme.lower().startswith("a") for terme in resultats)