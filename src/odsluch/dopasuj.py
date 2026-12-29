"""Dopasowuje utwory z bazy do Apple Music i zapisuje listę do przejrzenia.

    python -m src.odsluch.dopasuj

Wynik: src/odsluch/apple.csv. Autor przesłuchał listę, więc wiersze, które już w niej są, zostają bez zmian.
Dopisywane są tylko nowe utwory. Żeby dopasować utwór od nowa, usuń jego wiersz. Odpowiedzi Apple zostają w data/raw/apple,
więc przerwane pobieranie rusza od miejsca, w którym stanęło. Limit Apple: ok. 20 zapytań na minutę.
"""
import csv
import json
import logging
import re
import time
from pathlib import Path

import requests

from src.db import connect
from src.scraper.nazwy import klucz
from src.strona import buduj

log = logging.getLogger(__name__)
ADRES = "https://itunes.apple.com/search"
FOLDER = Path("data/raw/apple")
WCZESNIEJSZE = Path("data/raw/itunes")
WYNIK = Path(__file__).with_name("apple.csv")
POLA = ["song_id", "wykonawca", "tytul", "adres", "nagranie", "album_apple", "uwaga", "reczne", "uwagi Igor"]
ODSTEP = 3.1
KONCERT = re.compile(r"\b(live|koncert\w*|na żywo|unplugged)\b", re.I)
WERSJA = re.compile(r"\b(remix|mix|demo|acoustic|instrumental|re ?-? ?recorded|piano|sped up|slowed|rehearsal|"
                    r"take \d+|outtake|a cappella|karaoke|songs of surrender|session\w*)\b", re.I)
OBCY = re.compile(r"karaoke|tribute|made famous|cover band|in the style", re.I)
POMIJANE = {"", "the", "and", "i", "feat", "ft", "of", "band"}


def czysty(tytul: str) -> str:
    return klucz(re.sub(r"\(.*?\)|\[.*?\]| - .*", "", tytul)) or klucz(tytul)


def slowa(nazwa: str) -> set[str]:
    return {klucz(s) for s in re.split(r"[\s,/&]+", nazwa)} - POMIJANE


def ocen(u: list, r: dict) -> tuple | None:
    """Im mniejsza krotka, tym lepsze nagranie. None: to nie ten utwór."""
    _, tytul, wykonawca, rok, album = u[:5]
    adres = r.get("trackViewUrl", "")
    # Nagranie ze sklepu w innym kraju może nie zagrać w Polsce
    if not r.get("previewUrl") or "?i=" not in adres or "music.apple.com/pl/" not in adres:
        return None
    if czysty(r["trackName"]) != czysty(tytul) or not slowa(wykonawca) & slowa(r["artistName"]):
        return None
    plyta = r.get("collectionName", "")
    if OBCY.search(r["artistName"] + " " + plyta):
        return None
    nasze, ich = f"{tytul} {album}", f"{r['trackName']} {plyta}"
    koncert = bool(KONCERT.search(ich)) and not KONCERT.search(nasze)
    wersja = bool(WERSJA.search(r["trackName"])) and not WERSJA.search(tytul)
    inny = klucz(wykonawca) != klucz(r["artistName"])
    rok_apple = int(r.get("releaseDate", "0")[:4] or 0)
    inna_plyta = not (klucz(album or "") and klucz(album) in klucz(plyta))
    # Płyta przed wykonawcą: oryginał "Purple Rain" podpisany jest "Prince & The Revolution"
    return koncert, wersja, inna_plyta, inny, abs(rok_apple - (rok or rok_apple))


def wybierz(u: list, wyniki: list[dict]) -> tuple[tuple, dict] | None:
    pary = [(o, r) for r in wyniki if (o := ocen(u, r))]
    return min(pary, key=lambda p: p[0]) if pary else None


def uwaga(ocena: tuple) -> str:
    koncert, wersja, inna_plyta, inny, lata = ocena
    podejrzane = inna_plyta and (inny or lata > 4)  # składanka albo nieoznaczone nagranie z koncertu
    return ", ".join(t for z, t in ((koncert, "koncert"), (wersja, "inna wersja"), (podejrzane, "inna płyta")) if z)


def pobierz(u: list) -> list[dict]:
    plik = FOLDER / f"{u[0]}.json"
    if not plik.exists():
        for proba in range(4):
            r = requests.get(ADRES, timeout=20, params={"term": f"{u[2]} {u[1]}", "country": "PL",
                                                        "media": "music", "entity": "song", "limit": 50})
            if r.status_code == 200:
                break
            log.warning("Apple odpowiada %s, czekam", r.status_code)
            time.sleep(30 * (proba + 1))
        r.raise_for_status()
        plik.write_text(r.text, encoding="utf-8")
        time.sleep(ODSTEP)
    return json.loads(plik.read_text(encoding="utf-8"))["results"]


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    FOLDER.mkdir(parents=True, exist_ok=True)
    conn = connect()
    try:
        utwory = buduj.pobierz(conn)
    finally:
        conn.close()
    gotowe = {}
    if WYNIK.exists():
        with WYNIK.open(encoding="utf-8-sig", newline="") as f:
            gotowe = {(int(w["song_id"]), w["wykonawca"], w["tytul"]): w for w in csv.DictReader(f, delimiter=";")}
    dawne = [r for p in sorted(WCZESNIEJSZE.glob("*.json"))
             for r in json.loads(p.read_text(encoding="utf-8")).get("results", [])
             if r.get("trackName") and r.get("artistName")]
    wiersze = []
    for n, u in enumerate(utwory, 1):
        if (u[0], u[2], u[1]) in gotowe:
            wiersze.append(gotowe[u[0], u[2], u[1]])
            continue
        w = wybierz(u, dawne)
        if not w or any(w[0][:4]):
            w = min(filter(None, (w, wybierz(u, pobierz(u)))), key=lambda p: p[0], default=None)
        wiersz = dict.fromkeys(POLA, "") | {"song_id": u[0], "wykonawca": u[2], "tytul": u[1]}
        if w:
            o, r = w
            wiersz |= {"adres": re.sub(r"^https://music\.apple\.com/|&uo=\d+$", "", r["trackViewUrl"]),
                       "nagranie": r["trackName"], "album_apple": r.get("collectionName", ""), "uwaga": uwaga(o)}
        else:
            wiersz["uwaga"] = "brak w Apple"
        wiersze.append(wiersz)
        if n % 50 == 0:
            log.info("%d z %d", n, len(utwory))
    with WYNIK.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, POLA, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(wiersze)
    log.info("%d utworów, z odtwarzaczem %d, z uwagą %d", len(wiersze),
             sum(bool(w["adres"]) for w in wiersze), sum(bool(w["uwaga"]) for w in wiersze))


if __name__ == "__main__":
    main()
