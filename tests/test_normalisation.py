"""Tests de la règle de comparaison des textes."""

import pytest

from app.normalisation import normaliser


@pytest.mark.parametrize(
    ("entree", "attendu"),
    [
        ("CRYPT", "crypt"),  # majuscules
        ("CrYpT", "crypt"),  # casse mélangée
        ("crypt", "crypt"),  # déjà normalisé : inchangé
        ("Straße", "strasse"),  # casefold gère le ß allemand, lower() non
        ("", ""),  # chaîne vide
    ],
)
def test_normaliser_casse(entree, attendu):
    assert normaliser(entree) == attendu


def test_normaliser_unifie_les_accents():
    compose = "caf\u00e9"  # "é" en un seul caractère
    decompose = "cafe\u0301"  # "e" + accent combinant
    assert compose != decompose  # différents pour Python...
    assert normaliser(compose) == normaliser(decompose)  # ...identiques après normalisation


def test_normaliser_conserve_les_emojis():
    assert normaliser("Coucou 😊") == "coucou 😊"
