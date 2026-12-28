"""Wysyła zbudowaną stronę pod publiczny adres.

    python -m src.strona.publikuj           Cloudflare Pages, nazwa projektu z .env (CLOUDFLARE_PROJEKT)
    python -m src.strona.publikuj --zapas   GitHub Pages: ten sam plik na branchu gh-pages

Najpierw kontrola pliku. Zepsuta strona nie zastąpi działającej.
"""
import argparse
import json
import logging
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from dotenv import load_dotenv

from src.strona.buduj import WYNIK

log = logging.getLogger(__name__)
WRANGLER = "wrangler@4.177.0"
LATA = {1983, *range(1994, 2020), *range(2021, 2026)}
ZAPAS = "gh-pages"


class ZlaStrona(Exception):
    """Plik nie nadaje się do publikacji."""


def sprawdz_plik(plik: Path) -> int:
    """Zwraca liczbę utworów albo przerywa."""
    if not plik.is_file():
        raise ZlaStrona(f"Brak pliku {plik}. Najpierw: python -m src.strona.buduj")
    html = plik.read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="dane">(.*?)</script>', html, re.S)
    try:
        utwory = json.loads(m.group(1))
        lata = {int(rok) for u in utwory for rok in u[6]}
    except (AttributeError, ValueError, IndexError, TypeError) as e:
        raise ZlaStrona(f"Nie da się odczytać danych strony ({e!r})") from e
    if not LATA <= lata:
        raise ZlaStrona(f"Brakuje edycji: {sorted(LATA - lata)}")
    if len(utwory) < 600 or not html.rstrip().endswith("</html>"):
        raise ZlaStrona(f"Strona jest niekompletna: {len(utwory)} utworów")
    return len(utwory)


def na_cloudflare(plik: Path, projekt: str) -> None:
    npx = shutil.which("npx")
    if not npx:
        raise ZlaStrona("Brak npx. Potrzebny jest Node.js")
    # Osobny folder z jednym plikiem, żeby nic innego nie trafiło do sieci
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(plik, Path(t) / "index.html")
        subprocess.run([npx, "--yes", WRANGLER, "pages", "deploy", t, "--project-name", projekt,
                        "--branch", "main", "--commit-message", "Aktualizacja strony",
                        "--commit-dirty=true"], check=True, timeout=180)


def _git(*args: str, wejscie: str | None = None) -> str:
    return subprocess.run(["git", *args], input=wejscie, check=True, capture_output=True,
                          text=True, encoding="utf-8", timeout=60).stdout.strip()


def na_github(plik: Path) -> None:
    """Commit na gh-pages bez przełączania brancha i bez dotykania plików roboczych."""
    strona = _git("hash-object", "-w", "--no-filters", str(plik))
    pusty = _git("hash-object", "-w", "--stdin", wejscie="")
    drzewo = _git("mktree", wejscie=f"100644 blob {pusty}\t.nojekyll\n100644 blob {strona}\tindex.html\n")
    stary = _git("ls-remote", "origin", f"refs/heads/{ZAPAS}").split("\t")[0]
    if stary:
        _git("fetch", "origin", f"refs/heads/{ZAPAS}")
    commit = _git("commit-tree", drzewo, *(["-p", stary] if stary else []), "-m", "Zapasowa kopia strony")
    _git("push", "origin", f"{commit}:refs/heads/{ZAPAS}")


def publikuj(plik: Path = WYNIK, zapas: bool = False) -> None:
    ile = sprawdz_plik(plik)
    if zapas:
        na_github(plik)
        cel = "GitHub Pages"
    else:
        load_dotenv()
        projekt = os.getenv("CLOUDFLARE_PROJEKT")
        if not projekt:
            raise ZlaStrona("Brak CLOUDFLARE_PROJEKT w .env")
        na_cloudflare(plik, projekt)
        cel = "Cloudflare Pages"
    log.info("Opublikowano: %s, %d utworów", cel, ile)


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description="Publikacja strony")
    ap.add_argument("--zapas", action="store_true", help="wyślij kopię na GitHub Pages")
    try:
        publikuj(zapas=ap.parse_args().zapas)
    except (ZlaStrona, subprocess.SubprocessError) as e:
        raise SystemExit(f"NIE OPUBLIKOWANO: {e}")


if __name__ == "__main__":
    main()
