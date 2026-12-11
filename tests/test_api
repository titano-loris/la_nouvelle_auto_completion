"""Tests de l'API, sans lancer de serveur (TestClient appelle l'application en mémoire)."""

import pytest
from fastapi.testclient import TestClient

from app.fast_api import app, obtenir_trie
from app.trie import Trie

MOTS_ENONCE = [
    "cryptography",
    "cryptanalysis",
    "cryptographic algorithm",
    "cryptographers",
    "crystal",
    "credit",
]


@pytest.fixture
def client():
    """Client de test branché sur un petit trie connu, à la place du vrai dictionnaire."""
    trie = Trie()
    for mot in MOTS_ENONCE:
        trie.inserer(mot)
    app.dependency_overrides[obtenir_trie] = lambda: trie
    yield TestClient(app)
    app.dependency_overrides.clear()  # nettoyage : les autres tests retrouvent l'app normale


# --- Comportement nominal ---------------------------------------------------


def test_exemple_de_l_enonce(client):
    reponse = client.get("/autocomplete", params={"query": "crypt"})

    assert reponse.status_code == 200
    assert reponse.headers["content-type"] == "application/json"
    assert reponse.json() == [
        "cryptanalysis",
        "cryptographers",
        "cryptographic algorithm",
        "cryptography",
    ]


def test_parametre_limit(client):
    reponse = client.get("/autocomplete", params={"query": "cr", "limit": 2})
    assert reponse.json() == ["credit", "cryptanalysis"]


def test_insensible_a_la_casse(client):
    reponse = client.get("/autocomplete", params={"query": "CRYPT"})
    assert len(reponse.json()) == 4


def test_aucun_resultat(client):
    reponse = client.get("/autocomplete", params={"query": "xyz"})
    assert reponse.status_code == 200
    assert reponse.json() == []


# --- Validation des entrées (Pydantic) : 422, jamais 500 ---------------------


@pytest.mark.parametrize(
    "params",
    [
        {},  # query absent
        {"query": ""},  # query vide
        {"query": "a" * 101},  # query trop long
        {"query": "cr", "limit": 0},  # limit trop petit
        {"query": "cr", "limit": 51},  # limit trop grand
        {"query": "cr", "limit": "abc"},  # limit non numérique
    ],
)
def test_parametres_invalides_renvoient_422(client, params):
    reponse = client.get("/autocomplete", params=params)
    assert reponse.status_code == 422


# --- Scénario 3 : caractères spéciaux et emoji -------------------------------


@pytest.mark.parametrize("query", ["coucou 😊", "&", "#", "+", "%", "é", "日本"])
def test_caracteres_speciaux_ne_provoquent_pas_d_erreur(client, query):
    reponse = client.get("/autocomplete", params={"query": query})
    assert reponse.status_code == 200
    assert reponse.json() == []


# --- Intégration avec le vrai dictionnaire ----------------------------------


def test_avec_le_vrai_dictionnaire():
    try:
        obtenir_trie()
    except FileNotFoundError:
        pytest.skip("dictionnaire absent du dossier data/")

    reponse = TestClient(app).get("/autocomplete", params={"query": "ab"})

    assert reponse.status_code == 200
    resultats = reponse.json()
    assert len(resultats) == 4
    assert all(terme.lower().startswith("ab") for terme in resultats)