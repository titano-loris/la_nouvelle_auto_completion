import pytest

from app.trie import Trie

MOTS = ["cryptography", "cryptanalysis", "cryptographic algorithm", "cryptographers", "credit"]


@pytest.fixture
def trie():
    t = Trie()
    for mot in MOTS:
        t.inserer(mot)
    return t


def test_exemple_enonce(trie):
    assert trie.rechercher("crypt") == [
        "cryptanalysis",
        "cryptographers",
        "cryptographic algorithm",
        "cryptography",
    ]


def test_insensible_a_la_casse(trie):
    assert trie.rechercher("CRYPT") == trie.rechercher("crypt")


def test_limite(trie):
    assert trie.rechercher("cr", limite=2) == ["credit", "cryptanalysis"]


def test_aucun_resultat(trie):
    assert trie.rechercher("xyz") == []


def test_tri_alphabetique_sans_tenir_compte_de_la_casse():
    t = Trie()
    for mot in ["Zebra", "apple", "Mango"]:
        t.inserer(mot)
    assert t.rechercher("") == ["apple", "Mango", "Zebra"]


def test_unicode():
    t = Trie()
    t.inserer("caf\u00e9")  # é en un seul caractère
    assert t.rechercher("cafe\u0301") == ["caf\u00e9"]  # e + accent combinant
    assert t.rechercher("coucou 😊") == []