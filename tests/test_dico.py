# Tests pour la lecture des dictionnaires

import pytest

from app.dico import charger_dictionnaire, extraire_terme

# --- extraire_terme : une ligne -> un terme ou None -------------------------


@pytest.mark.parametrize(
    ("ligne", "attendu"),
    [
        ("11111\tabacus", "abacus"),  # eff_large_wordlist : 5 dés à 6 faces + tabulation
        ("11111 abacus", "abacus"),  # numéro séparé par un espace
        ("1-1-1 aided", "aided"),  # listes thématiques : 3 lancers d'un dé à 20 faces
        ("2-6-10 disappearing", "disappearing"),  # numéros à 2 chiffres
        ("1-2-3 nearly-headless", "nearly-headless"),  # tiret dans le terme conservé
        ("1-1-1 death star", "death star"),  # terme de plusieurs mots conservé
        ("11111\tabacus\t", "abacus"),  # espaces finaux retirés
        ("11111\t1984", "1984"),  # un terme numérique reste un terme
    ],
)
def test_extraire_terme_lignes_de_donnees(ligne, attendu):
    assert extraire_terme(ligne) == attendu


@pytest.mark.parametrize(
    "ligne",
    [
        "",  # ligne vide
        "   ",  # espaces seuls
        "11111",  # numéro sans terme
        "11111\t",  # numéro suivi d'une tabulation seule
        "A Star Wars-inspired Wordlist",  # ligne d'en-tête
        "The list was created by the Electronic Frontier Foundation (3.0 license).",
        "abacus",  # mot sans numéro : hors format
    ],
)
def test_extraire_terme_ignore_les_lignes_hors_donnees(ligne):
    assert extraire_terme(ligne) is None


# --- charger_dictionnaire : un fichier -> un trie ---------------------------


def test_charger_dictionnaire(tmp_path):
    fichier = tmp_path / "dico.txt"
    fichier.write_text("11111\tcryptography\n11112\tcrew\n\n11113\tcredit\n", encoding="utf-8")

    trie = charger_dictionnaire(fichier)

    assert trie.rechercher("cr") == ["credit", "crew", "cryptography"]


def test_charger_dictionnaire_ignore_l_en_tete(tmp_path):
    fichier = tmp_path / "dico_en_tete.txt"
    fichier.write_text(
        "A Star Wars-inspired Wordlist\n\nThis wordlist was created by...\n\n1-1-1 aided\n",
        encoding="utf-8",
    )

    assert charger_dictionnaire(fichier).rechercher("", limite=10) == ["aided"]


def test_charger_dictionnaire_mac_roman_et_fins_de_ligne_cr(tmp_path):
    # Reproduit le format réel des listes thématiques EFF 2018 :
    # encodage Mac Roman (0xD5 = apostrophe typographique) et fins de ligne "\r"
    fichier = tmp_path / "dico_mac.txt"
    fichier.write_bytes(b"FANDOM\xd5s wordlist\r\r1-1-1 limited\r1-1-2 pardon\r")

    trie = charger_dictionnaire(fichier)

    assert trie.rechercher("", limite=10) == ["limited", "pardon"]


def test_charger_dictionnaire_avec_bom(tmp_path):
    fichier = tmp_path / "dico_bom.txt"
    fichier.write_text("11111\tabacus\n", encoding="utf-8-sig")  # le BOM précède la 1re ligne

    assert charger_dictionnaire(fichier).rechercher("aba") == ["abacus"]


def test_charger_dictionnaire_accents_utf8(tmp_path):
    fichier = tmp_path / "dico_accents.txt"
    fichier.write_text("11111\tcafé\n11112\tcrème\n", encoding="utf-8")

    assert charger_dictionnaire(fichier).rechercher("CAF") == ["café"]


def test_fichier_absent(tmp_path):
    with pytest.raises(FileNotFoundError):
        charger_dictionnaire(tmp_path / "inexistant.txt")