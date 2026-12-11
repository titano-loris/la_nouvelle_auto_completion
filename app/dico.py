#Chargement des dictionnaires

import re
from pathlib import Path

from app.trie import Trie

# Ligne de données : numéro de dés ("11111" ou "1-1-1"), espace(s), puis le terme
LIGNE_EFF = re.compile(r"^\d+(?:-\d+)*\s+(.+?)\s*$")


def extraire_terme(ligne: str) -> str | None:
    """ condition qui renvoie le terme s'il y a une correspondance, 
        sinon "None"
    """
    resultat = LIGNE_EFF.match(ligne)
    return resultat.group(1) if resultat else None


def charger_dictionnaire(chemin: Path) -> Trie:
    octets = chemin.read_bytes()
    try:
        texte = octets.decode("utf-8")
    except UnicodeDecodeError:
        texte = octets.decode("mac_roman")
    trie = Trie()
    for ligne in texte.splitlines():  # gère \n, \r\n et \r
        terme = extraire_terme(ligne)
        if terme:
            trie.inserer(terme)
    return trie