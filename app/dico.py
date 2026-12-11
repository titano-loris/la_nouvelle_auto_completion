#Lecture des dictionnaires EFF et construction du trie

import re
from pathlib import Path

from app.trie import Trie

# Numéro de dés en début de ligne suivi d'espaces : "11111 abacus" -> "abacus"
_NUMERO_EN_TETE = re.compile(r"^\d+\s+")


def extraire_termes(ligne: str) -> list[str]:
    """
    Extrait le ou les termes d'une ligne EFF, quel que soit son format.

    Formats gérés :
    - "11111<tab>abacus"           (numéro de dés + terme)
    - "11111<tab>abacus<tab>"      (variante en colonnes)
    - "abacus"                     (un terme par ligne)
    - "11111 abacus"               (numéro séparé par des espaces)
    Les colonnes purement numériques (numéros de dés) sont ignorées.
    """
    if "\t" in ligne:
        colonnes = ligne.split("\t")
    else:
        colonnes = [_NUMERO_EN_TETE.sub("", ligne)]

    termes: list[str] = []
    for colonne in colonnes:
        terme = colonne.strip()
        if terme and not terme.isdigit():
            termes.append(terme)
    return termes


def charger_dictionnaire(chemin: Path) -> Trie:
    """Lit un fichier EFF et renvoie un trie contenant tous ses termes."""
    trie = Trie()
    with chemin.open(encoding="utf-8-sig") as fichier:  # utf-8-sig : ignore un éventuel BOM
        for ligne in fichier:
            for terme in extraire_termes(ligne):
                trie.inserer(terme)
    return trie