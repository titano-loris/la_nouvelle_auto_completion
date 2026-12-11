import pytest
from fastapi.testclient import TestClient

from app import fast_api
from app.trie import Trie

""" monkeypatch.setattr(fast_api, "trie", petit_trie) remplace temporairement la variable trie 
    du module, et remet automatiquement l'original à la fin du test : 
    pas besoin de nettoyer à la main.
"""
@pytest.fixture
def client(monkeypatch):
    petit_trie = Trie()
    for mot in ["cryptography", "cryptanalysis", "cryptographic algorithm", "cryptographers"]:
        petit_trie.inserer(mot)
    monkeypatch.setattr(fast_api, "trie", petit_trie)  # remplace le dictionnaire le temps du test
    return TestClient(fast_api.app)


def test_exemple_enonce(client):
    reponse = client.get("/autocomplete", params={"query": "crypt"})
    assert reponse.status_code == 200
    assert reponse.json() == [
        "cryptanalysis",
        "cryptographers",
        "cryptographic algorithm",
        "cryptography",
    ]


@pytest.mark.parametrize("params", [{}, {"query": ""}, {"query": "cr", "limit": 0}])
def test_parametres_invalides(client, params):
    assert client.get("/autocomplete", params=params).status_code == 422


def test_emoji_pas_d_erreur_500(client):
    reponse = client.get("/autocomplete", params={"query": "coucou 😊"})
    assert reponse.status_code == 200
    assert reponse.json() == []