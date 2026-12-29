"""Wysyła zbudowaną stronę pod publiczny adres.

    python -m src.strona.publikuj           Cloudflare Pages, nazwa projektu z .env (CLOUDFLARE_PROJEKT)
    python -m src.strona.publikuj --zapas   GitHub Pages: ten sam plik na branchu gh-pages

Najpierw kontrola pliku i pytanie o zgodę. Zepsuta strona nie zastąpi działającej.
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
from src.top6 import lista

log = logging.getLogger(__name__)
WRANGLER = "wrangler@4.177.0"
LATA = {1983, *range(1994, 2020), *range(2021, 2026)}
ZAPAS = "gh-pages"


class ZlaStrona(Exception):
    """Plik nie nadaje się do publikacji."""


def sprawdz_skrypty(html: str) -> None:
    """Błąd składni zatrzymałby całą stronę, więc Node.js czyta skrypty bez uruchamiania."""
    node = shutil.which("node")
    if not node:
        raise ZlaStrona("Brak Node.js, nie da się sprawdzić kodu strony")
    for kod in re.findall(r"<script>(.*?)</script>", html, re.S):
        if subprocess.run([node, "--check", "-"], input=kod, capture_output=True, text=True,
                          encoding="utf-8", timeout=30).returncode:
            raise ZlaStrona("Błąd składni w kodzie strony")


def sprawdz_plik(plik: Path) -> int:
    """Zwraca liczbę utworów albo przerywa."""
    if not plik.is_file():
        raise ZlaStrona(f"Brak pliku {plik}. Najpierw: python -m src.strona.buduj")
    html = plik.read_text(encoding="utf-8")
    def blok(nazwa):
        return json.loads(re.search(
            rf'<script type="application/json" id="{nazwa}">(.*?)</script>', html, re.S).group(1))
    try:
        utwory, zywo, odsluch = blok("dane"), blok("zywo"), blok("odsluch")
        lata = {int(rok) for u in utwory for rok in u[6]}
        miejsca = [int(m[1]) for m in zywo["m"]] if zywo else []
    except (AttributeError, ValueError, IndexError, TypeError) as e:
        raise ZlaStrona(f"Nie da się odczytać danych strony ({e!r})") from e
    if not odsluch:
        raise ZlaStrona("To wersja do artefaktu, bez odtwarzacza Apple")
    if len(odsluch.get("apple", {})) < 600:
        raise ZlaStrona("Lista Apple Music jest pusta albo niepełna")
    if not LATA <= lata:
        raise ZlaStrona(f"Brakuje edycji: {sorted(LATA - lata)}")
    if len(set(miejsca)) != len(miejsca) or not all(1 <= m <= lista.LICZBA_MIEJSC for m in miejsca):
        raise ZlaStrona("Miejsca na żywo są powtórzone albo spoza 1-357")
    if len(utwory) < 600 or "function show(" not in html or not html.rstrip().endswith("</html>"):
        raise ZlaStrona(f"Strona jest niekompletna: {len(utwory)} utworów")
    sprawdz_skrypty(html)
    # Strona musi pokazywać to, co autor zatwierdził, a nie poprzednią wersję
    gotowe = lista.FOLDER / "zatwierdzone.csv"
    if gotowe.exists() and lista.ROK not in lata and (
            gotowe.stat().st_mtime > plik.stat().st_mtime or len(lista.czytaj_csv(gotowe)) != len(miejsca)):
        raise ZlaStrona("Strona jest starsza niż zatwierdzona lista. Uruchom: python -m src.top6.zatwierdz")
    return len(utwory)


def na_cloudflare(plik: Path, projekt: str) -> None:
    npx = shutil.which("npx")
    if not npx:
        raise ZlaStrona("Brak npx. Potrzebny jest Node.js")
    # Osobny folder z jednym plikiem, żeby nic innego nie trafiło do sieci
    with tempfile.TemporaryDirectory() as t:
        shutil.copy(plik, Path(t) / "index.html")
        # Zewnętrzny program nie dostaje danych logowania do bazy
        env = {k: v for k, v in os.environ.items() if not k.startswith("DB_")}
        subprocess.run([npx, "--yes", WRANGLER, "pages", "deploy", t, "--project-name", projekt,
                        "--branch", "main", "--commit-message", "Aktualizacja strony",
                        "--commit-dirty=true"], check=True, timeout=180, env=env)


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
    args = ap.parse_args()
    try:
        ile = sprawdz_plik(WYNIK)
        if input(f"Opublikować {WYNIK} ({ile} utworów)? [t/n] ").strip().lower() not in lista.TAK:
            return
        publikuj(zapas=args.zapas)
    except (ZlaStrona, subprocess.SubprocessError) as e:
        raise SystemExit(f"NIE OPUBLIKOWANO: {e}")


if __name__ == "__main__":
    main()
