"""Porównywanie nazw utworów i wykonawców z różnych źródeł."""
import re
import unicodedata


def klucz(tekst: str) -> str:
    """Upraszcza nazwę do porównań: bez nawiasów, akcentów, 'the' i znaków specjalnych."""
    t = tekst.lower().replace("ł", "l").replace("&", " and ")
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    t = re.sub(r"\(.*?\)|\[.*?\]", " ", t)
    t = re.sub(r"\bthe\b", " ", t)
    return re.sub(r"[^a-z0-9]", "", t)


def klucz_utworu(wykonawca: str, tytul: str) -> str:
    return f"{klucz(wykonawca)}|{klucz(tytul)}"
