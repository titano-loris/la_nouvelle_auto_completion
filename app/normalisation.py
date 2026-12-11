"permet de normalisé le texte en gérent les différent caractéres"
import unicodedata

def normaliser(texte: str) -> str:
    """Forme utilisée pour comparer les textes : Unicode unifié et sans casse.
     normalize() permet uniformisé les caractéres même s'il arrive en deux morceaux (e + accent).
     casefold() gére les caractéres spéciaux comme le ß allemand"""
    return unicodedata.normalize("NFC", texte).casefold()