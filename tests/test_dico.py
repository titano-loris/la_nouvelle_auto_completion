"""Tests de la lecture des dictionnaires EFF."""

import pytest

from app.dico import charger_dictionnaire, extraire_termes

# --- extraire_termes : une ligne -> des termes ------------------------------


@pytest.mark.parametrize(
    ("ligne", "attendu"),
    [
        ("11111\tabacus\n", ["abacus"]),  # format eff_large_wordlist
        ("11111\tabacus\t\n", ["abacus"]),  # variante avec colonne vide
        ("abacus\n", ["abacus"]),  # un terme par ligne
        ("11111 abacus\n", ["abacus"]),  # numéro séparé par un espace
        ("1111\tdeath star\n", ["death star"]),  # terme de plusieurs mots conservé
        ("death star\n", ["death star"]),  # idem, sans numéro
        ("11111\tabacus\t11112\tabdomen\n", ["abacus", "abdomen"]),  # plusieurs colonnes
    ],
)
def test_extraire_termes_formats_eff(ligne, attendu):
    assert extraire_termes(ligne) == attendu


@pytest.mark.parametrize("ligne", ["", "\n", "   \n", "\t\n", "11111\n", "11111\t\n"])
def test_extraire_termes_lignes_sans_terme(ligne):
    assert extraire_termes(ligne) == []


# --- charger_dictionnaire : un fichier -> un trie ---------------------------


def test_charger_dictionnaire(tmp_path):
    fichier = tmp_path / "dico.txt"
    fichier.write_text("11111\tcryptography\n11112\tcrew\n\n11113\tcredit\n", encoding="utf-8")

    trie = charger_dictionnaire(fichier)

    assert trie.rechercher("cr") == ["credit", "crew", "cryptography"]


def test_charger_dictionnaire_avec_bom(tmp_path):
    fichier = tmp_path / "dico_bom.txt"
    fichier.write_text("abacus\n", encoding="utf-8-sig")  # le BOM précède le 1er mot

    assert charger_dictionnaire(fichier).rechercher("aba") == ["abacus"]


def test_charger_dictionnaire_accents(tmp_path):
    fichier = tmp_path / "dico_accents.txt"
    fichier.write_text("café\ncrème\n", encoding="utf-8")

    assert charger_dictionnaire(fichier).rechercher("CAF") == ["café"]


def test_fichier_absent(tmp_path):
    with pytest.raises(FileNotFoundError):
        charger_dictionnaire(tmp_path / "inexistant.txt")