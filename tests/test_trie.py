"""Tests unitaires de la structure de données Trie."""

import pytest

from app.trie import Trie

# Exemple de l'énoncé, enrichi de mots qui partagent le même début
MOTS_EXEMPLE = [
    "cryptography",
    "cryptanalysis",
    "cryptographic algorithm",
    "cryptographers",
    "crystal",
    "credit",
    "crew",
]


@pytest.fixture
def trie() -> Trie:
    """Un trie neuf, rempli avec MOTS_EXEMPLE, pour chaque test."""
    t = Trie()
    for mot in MOTS_EXEMPLE:
        t.inserer(mot)
    return t


# --- Comportement nominal : l'exemple de l'énoncé ---------------------------


def test_exemple_de_l_enonce(trie):
    assert trie.rechercher("crypt") == [
        "cryptanalysis",
        "cryptographers",
        "cryptographic algorithm",
        "cryptography",
    ]


def test_resultats_tries_alphabetiquement(trie):
    resultats = trie.rechercher("cr", limite=10)
    assert resultats == sorted(resultats)


def test_mot_court_avant_ses_prolongements(trie):
    trie.inserer("crypto")
    # "crypto" est un préfixe de "cryptographers" : il doit passer avant
    assert trie.rechercher("crypto", limite=2) == ["crypto", "cryptographers"]


# --- La limite --------------------------------------------------------------


@pytest.mark.parametrize("limite", [1, 2, 3, 4])
def test_respecte_la_limite(trie, limite):
    assert len(trie.rechercher("cr", limite=limite)) == limite


def test_limite_par_defaut_a_4(trie):
    assert len(trie.rechercher("cr")) == 4


def test_moins_de_resultats_que_la_limite(trie):
    assert trie.rechercher("crys", limite=4) == ["crystal"]


def test_limite_zero_renvoie_une_liste_vide(trie):
    assert trie.rechercher("cr", limite=0) == []


# --- La casse ---------------------------------------------------------------


@pytest.mark.parametrize("prefixe", ["CRYPT", "Crypt", "cRyPt"])
def test_recherche_insensible_a_la_casse(trie, prefixe):
    assert trie.rechercher(prefixe) == trie.rechercher("crypt")


def test_conserve_l_orthographe_d_origine():
    t = Trie()
    t.inserer("Paris")
    assert t.rechercher("par") == ["Paris"]


def test_tri_ignore_la_casse():
    t = Trie()
    for mot in ["Zebra", "apple", "Mango"]:
        t.inserer(mot)
    # un tri naïf mettrait les majuscules en premier : Mango, Zebra, apple
    assert t.rechercher("", limite=3) == ["apple", "Mango", "Zebra"]


# --- Les cas limites --------------------------------------------------------


def test_prefixe_inexistant(trie):
    assert trie.rechercher("xyz") == []


def test_prefixe_plus_long_que_tous_les_mots(trie):
    assert trie.rechercher("cryptographyyyyy") == []


def test_mot_exact_est_retourne(trie):
    assert trie.rechercher("crew") == ["crew"]


def test_trie_vide():
    assert Trie().rechercher("a") == []


def test_doublons_ignores():
    t = Trie()
    t.inserer("crypto")
    t.inserer("crypto")
    assert t.rechercher("crypto") == ["crypto"]


@pytest.mark.parametrize("ligne_vide", ["", "   ", "\n", "\t"])
def test_lignes_vides_ignorees(ligne_vide):
    t = Trie()
    t.inserer(ligne_vide)
    assert t.rechercher("") == []


def test_espaces_autour_du_mot_supprimes():
    t = Trie()
    t.inserer("  crypto\n")
    assert t.rechercher("cry") == ["crypto"]


# --- Unicode (scénario 3 de l'énoncé) ---------------------------------------


def test_accents_composes_et_decomposes():
    t = Trie()
    t.inserer("caf\u00e9")  # "é" en un caractère
    assert t.rechercher("cafe\u0301") == ["caf\u00e9"]  # "e" + accent combinant


def test_emoji_ne_provoque_pas_d_erreur(trie):
    assert trie.rechercher("coucou 😊") == []
