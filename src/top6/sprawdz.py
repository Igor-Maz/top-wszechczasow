"""Szuka nowych miejsc 6. Topu i dopisuje je do listy do akceptacji. Niczego nie publikuje.

    python -m src.top6.sprawdz --watek URL          forum co 15 minut, do przerwania Ctrl+C
    python -m src.top6.sprawdz --watek URL --raz    jedno sprawdzenie
    python -m src.top6.sprawdz --plik lista.txt     lista wklejona do pliku, np. z Facebooka

Przy każdym sprawdzeniu forum pyta też o publiczne wyniki Radia 357.
"""
import argparse
import logging
import time
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

import requests
from bs4 import BeautifulSoup

from src.db import connect
from src.scraper import radio357_json
from src.top6 import lista

log = logging.getLogger(__name__)
CO_ILE = 15 * 60
FORUM = "forum.lp3.pl"
NAGLOWKI = {"User-Agent": "Mozilla/5.0 (prywatny skrypt, co 15 minut)"}


def katalog_z_bazy() -> lista.Katalog:
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT s.song_id, s.title, a.artist_name, s.rok_wydania
                FROM dim_songs s JOIN bridge_song_artist USING (song_id) JOIN dim_artists a USING (artist_id)""")
            return lista.Katalog([lista.Utwor(*w) for w in cur.fetchall()])
    finally:
        conn.close()


def tekst_wpisow(html: str) -> dict[str, str]:
    """{id wpisu: tekst} z jednej strony wątku."""
    zupa, wynik = BeautifulSoup(html, "html.parser"), {}
    for wpis in zupa.select("div.post"):
        tresc = wpis.select_one(".content")
        if tresc:
            for cytat in tresc.select("blockquote"):  # cytowana lista to powtórka
                cytat.decompose()
            for br in tresc.find_all("br"):
                br.replace_with("\n")
            wynik[wpis.get("id", str(len(wynik)))] = tresc.get_text()
    return wynik


def pobierz_watek(url: str) -> str:
    """Tekst wszystkich stron wątku."""
    adres = urlsplit(url)
    temat = parse_qs(adres.query).get("t", [""])[0]
    if adres.hostname != FORUM or not temat.isdigit():
        raise ValueError(f"To nie jest link do wątku na {FORUM}: {url}")
    wpisy: dict[str, str] = {}
    for _ in range(40):
        zapytanie = urlencode({"t": temat, "start": len(wpisy)})
        resp = requests.get(f"https://{FORUM}/viewtopic.php?{zapytanie}", timeout=20, headers=NAGLOWKI)
        resp.raise_for_status()
        nowe = {k: v for k, v in tekst_wpisow(resp.text).items() if k not in wpisy}
        if not nowe:
            break
        wpisy |= nowe
    if not wpisy:
        raise ValueError("Wątek nie ma wpisów albo forum zmieniło wygląd")
    return "\n".join(wpisy.values())


def z_forum(url: str) -> tuple[list[tuple[int, str]], set[tuple[int, str]]]:
    """(wszystkie miejsca, te spoza formatu „●"). W wątku piszą różne osoby, także swoje typy."""
    tekst = pobierz_watek(url)
    wszystkie = lista.czytaj_tekst(tekst)
    z_listy = lista.czytaj_tekst("\n".join(w for w in tekst.splitlines() if "●" in w))
    return wszystkie, set(wszystkie) - set(z_listy)


def z_radia() -> list[tuple[int, str]]:
    """Publiczne wyniki 6. Topu. Przed końcem emisji radio ich zwykle nie podaje, więc pusto to nie błąd."""
    try:
        dostepne = radio357_json.wybierz_edycje(
            radio357_json._get_json(f"{radio357_json.API}/top/all")["_embedded"]["charts"])
        dane = radio357_json._get_json(f"{radio357_json.API}/{dostepne[6]}/results/public")
        return [(int(x["meta"]["position"]), f"{x['artist'].strip()} - {x['name'].strip()}")
                for x in dane["results"]["mainChart"]["items"]]
    except (requests.RequestException, KeyError, TypeError, ValueError, AttributeError) as e:
        log.info("Radio jeszcze nie podaje wyników (%s)", type(e).__name__)
        return []


def dopisz(znalezione, katalog, folder: Path = lista.FOLDER, obce=()) -> int:
    plik = folder / "do_akceptacji.csv"
    czekajace = lista.czytaj_csv(plik)
    nowe = lista.nowe_propozycje(znalezione, katalog, czekajace,
                                 lista.czytaj_csv(folder / "zatwierdzone.csv"),
                                 lista.czytaj_csv(folder / "historia.csv"), obce)
    if nowe:
        lista.zapisz_csv(plik, czekajace + nowe, lista.KOL_PROPOZYCJE)
        watpliwe = sum(w["status"] != lista.PEWNE for w in nowe)
        log.info("\a%d nowych miejsc, %d do sprawdzenia: %s", len(nowe), watpliwe, plik)
    else:
        log.info("Nic nowego, na liście z tego źródła jest %d miejsc", len(znalezione))
    return len(nowe)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M")
    ap = argparse.ArgumentParser(description="Nowe miejsca 6. Topu, do akceptacji")
    skad = ap.add_mutually_exclusive_group(required=True)
    skad.add_argument("--watek", help="adres wątku na forum LP3")
    skad.add_argument("--plik", type=Path, help="plik tekstowy z wklejoną listą")
    ap.add_argument("--raz", action="store_true", help="sprawdź raz i zakończ")
    ap.add_argument("--folder", type=Path, default=lista.FOLDER, help="inny folder, np. do próby")
    args = ap.parse_args()

    katalog = katalog_z_bazy()
    if args.plik:
        dopisz(lista.czytaj_tekst(args.plik.read_text(encoding="utf-8-sig")), katalog, args.folder)
        return
    while True:
        # Awaria źródła nie kończy pracy: zapisujemy ją i próbujemy za kwadrans
        for nazwa, zrodlo in (("Forum", lambda: z_forum(args.watek)), ("Radio", lambda: (z_radia(), ()))):
            try:
                znalezione, obce = zrodlo()
                if znalezione:
                    dopisz(znalezione, katalog, args.folder, obce)
            except PermissionError:
                log.warning("Lista jest otwarta w Excelu. Zamknij plik, dopiszę następnym razem")
            except (requests.RequestException, ValueError) as e:
                log.warning("%s: nie udało się (%s). Próbuję dalej", nazwa, e)
        if args.raz:
            return
        time.sleep(CO_ILE)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
