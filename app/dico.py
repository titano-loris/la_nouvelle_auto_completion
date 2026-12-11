#Lecture des dictionnaires EFF et construction du trie

import re
from pathlib import Path

from app.trie import Trie

# Une ligne de données = numéro de dés + espace(s) ou tabulation + terme.
# Numéro : "11111" (5 lancers d'un dé à 6 faces) ou "1-1-1" (3 lancers d'un dé à 20 faces).
_LIGNE_DE_DONNEES = re.compile(r"^\d+(?:-\d+)*\s+(?P<terme>.+?)\s*$")


def extraire_terme(ligne: str) -> str | None:
    """Renvoie le terme d'une ligne de données, ou None pour un en-tête ou une ligne vide."""
    correspondance = _LIGNE_DE_DONNEES.match(ligne)
    if correspondance is None:
        return None
    return correspondance.group("terme")


def lire_texte(chemin: Path) -> str:
    """Lit un fichier en UTF-8, ou en Mac Roman si ce n'est pas de l'UTF-8 valide.

    Les listes thématiques de l'EFF (2018) sont encodées en Mac Roman, avec des fins
    de ligne "\\r" : splitlines() gère toutes les fins de ligne (\\n, \\r\\n, \\r).
    """
    octets = chemin.read_bytes()
    try:
        return octets.decode("utf-8-sig")  # utf-8-sig : ignore un éventuel BOM
    except UnicodeDecodeError:
        return octets.decode("mac_roman")


def charger_dictionnaire(chemin: Path) -> Trie:
    """Lit un fichier EFF et renvoie un trie contenant tous ses termes."""
    trie = Trie()
    for ligne in lire_texte(chemin).splitlines():
        terme = extraire_terme(ligne)
        if terme is not None:
            trie.inserer(terme)
    return trie