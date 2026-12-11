from app.normalisation import normaliser


class Noeud:
    """Un nœud du trie : une lettre sur le chemin d'un ou plusieurs mots."""

    __slots__ = ("enfants", "mots")      # économise la mémoire : des milliers de nœuds

    def __init__(self) -> None:
        self.enfants: dict[str, Noeud] = {}   # lettre -> nœud suivant
        self.mots: list[str] = []             # mots d'origine qui se terminent ICI


class Trie:
    """Arbre de préfixes pour l'auto-complétion."""

    def __init__(self) -> None:
        self.racine = Noeud()

    def inserer(self, mot: str) -> None:
        """Ajoute un mot. Coût : O(L), L = longueur du mot."""
        cle = normaliser(mot.strip())
        if not cle:
            return                                # on ignore les lignes vides
        noeud = self.racine
        for lettre in cle:                        # on descend lettre par lettre,
            noeud = noeud.enfants.setdefault(lettre, Noeud())   # en créant le chemin si besoin
        if mot.strip() not in noeud.mots:         # évite les doublons
            noeud.mots.append(mot.strip())

    def rechercher(self, prefixe: str, limite: int = 4) -> list[str]:
        """Renvoie au plus `limite` mots commençant par `prefixe`, par ordre alphabétique."""
        # 1. Descendre le préfixe : O(m), m = longueur du préfixe
        noeud = self.racine
        for lettre in normaliser(prefixe):
            noeud = noeud.enfants.get(lettre)
            if noeud is None:
                return []                         # aucun mot ne commence ainsi
        # 2. Collecter les mots sous ce nœud, dans l'ordre, et s'arrêter à `limite`
        resultats: list[str] = []
        self._collecter(noeud, resultats, limite)
        return resultats

    def _collecter(self, noeud: Noeud, resultats: list[str], limite: int) -> None:
        """Parcours en profondeur, enfants par ordre alphabétique, arrêt dès la limite."""
        for mot in sorted(noeud.mots):            # un mot qui se termine ici passe avant
            if len(resultats) >= limite:          # ceux qui le prolongent ("crypt" < "crypto")
                return
            resultats.append(mot)
        for lettre in sorted(noeud.enfants):      # enfants dans l'ordre alphabétique
            if len(resultats) >= limite:
                return                            # ARRÊT : on ne visite pas le reste
            self._collecter(noeud.enfants[lettre], resultats, limite)