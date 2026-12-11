"""Arbre de préfixes (trie) pour l'auto-complétion."""

from app.normalisation import normaliser


class Noeud:
    """Un nœud du trie : une lettre sur le chemin d'un ou plusieurs mots."""

    def __init__(self) -> None:
        self.enfants: dict[str, Noeud] = {}  # lettre -> nœud suivant
        self.mots: list[str] = []  # mots d'origine qui se terminent ici


class Trie:
    """Stocke des mots et retrouve ceux qui commencent par un préfixe donné."""

    def __init__(self) -> None:
        self.racine = Noeud()

    def inserer(self, mot: str) -> None:
        """Ajoute un mot au trie. Complexité : O(L), L = longueur du mot."""
        mot = mot.strip()
        cle = normaliser(mot)
        if not cle:
            return
        noeud = self.racine
        for lettre in cle:
            noeud = noeud.enfants.setdefault(lettre, Noeud())
        if mot not in noeud.mots:
            noeud.mots.append(mot)

    def rechercher(self, prefixe: str, limite: int = 4) -> list[str]:
        """Renvoie au plus `limite` mots commençant par `prefixe`, triés alphabétiquement."""
        noeud = self.racine
        for lettre in normaliser(prefixe):
            noeud = noeud.enfants.get(lettre)
            if noeud is None:
                return []
        resultats: list[str] = []
        self._collecter(noeud, resultats, limite)
        return resultats

    def _collecter(self, noeud: Noeud, resultats: list[str], limite: int) -> None:
        """Parcours en profondeur dans l'ordre alphabétique, arrêté dès `limite` mots."""
        for mot in sorted(noeud.mots):
            if len(resultats) >= limite:
                return
            resultats.append(mot)
        for lettre in sorted(noeud.enfants):
            if len(resultats) >= limite:
                return
            self._collecter(noeud.enfants[lettre], resultats, limite)
