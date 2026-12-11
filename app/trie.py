#Trie (arbre de préfixes) pour l'auto-complétion

import unicodedata


def normaliser(texte: str) -> str:
    """Forme utilisée pour comparer les textes : Unicodedata unifié et sans casse.
    normalize() permet uniformisé les caractéres même s'il arrive en deux morceaux (e + accent).
    casefold() gére les caractéres spéciaux comme le ß allemand
    """
    return unicodedata.normalize("NFC", texte).casefold()


class Noeud:
    def __init__(self) -> None:
        self.enfants: dict[str, Noeud] = {}  # lettre -> nœud suivant
        self.mots: list[str] = []  # mots d'origine qui se terminent ici


class Trie:
    def __init__(self) -> None:
        self.racine = Noeud()

    def inserer(self, mot: str) -> None:
        noeud = self.racine
        for lettre in normaliser(mot):
            noeud = noeud.enfants.setdefault(lettre, Noeud())
        if mot not in noeud.mots:
            noeud.mots.append(mot)

    def rechercher(self, prefixe: str, limite: int = 4) -> list[str]:
        noeud = self.racine
        for lettre in normaliser(prefixe):
            noeud = noeud.enfants.get(lettre)
            if noeud is None:
                return []
        resultats: list[str] = []
        self._collecter(noeud, resultats, limite)
        return resultats

    def _collecter(self, noeud: Noeud, resultats: list[str], limite: int) -> None:
        # Parcours en profondeur, enfants par ordre alphabétique : les mots sortent
        # déjà triés, et on s'arrête dès que la limite est atteinte.
        for mot in sorted(noeud.mots):
            if len(resultats) == limite:
                return
            resultats.append(mot)
        for lettre in sorted(noeud.enfants):
            if len(resultats) == limite:
                return
            self._collecter(noeud.enfants[lettre], resultats, limite)