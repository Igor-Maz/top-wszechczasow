"""Import „N. Top Radia 357" z publicznego JSON-a do PostgreSQL.

Uruchomienie z głównego folderu projektu:
    python -m src.scraper.radio357_json            pobierz i zapisz
    python -m src.scraper.radio357_json --proba    pobierz, pokaż zmiany, niczego nie zapisuj
    python -m src.scraper.radio357_json --z-plikow użyj odpowiedzi zapisanych w data/raw
"""
import argparse
import json
import logging
import re
from datetime import date
from pathlib import Path

import requests

from src.db import connect
from src.scraper.nazwy import klucz_utworu

API = "https://static.radio357.pl/api/content/v1/charts"
RAW_DIR = Path("data/raw/radio357")
EDYCJE = (1, 2, 3, 4, 5)
LICZBA_MIEJSC = 357
# W dim_notowania edycja nr 1 ma ID 27, nr 2 ma ID 28 itd.
PRZESUNIECIE_ID = 26

log = logging.getLogger(__name__)


class BledneDane(Exception):
    """Źródło lub baza nie wygląda tak, jak oczekujemy. Import się zatrzymuje."""


# ---------- pobieranie ----------

def wybierz_edycje(charts: list[dict]) -> dict[int, str]:
    """Zwraca {nr edycji: uuid}. Dokładna nazwa odcina Polski Top, Metal Top itd."""
    wynik = {}
    for chart in charts:
        m = re.fullmatch(r"(\d+)\. Top Radia 357", chart["name"])
        if m:
            wynik[int(m.group(1))] = chart["uuid"]
    return wynik


def _get_json(url: str) -> dict:
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    return resp.json()


def pobierz(edycje=EDYCJE) -> dict[int, dict]:
    """Pobiera edycje i zapisuje surowe odpowiedzi, na wypadek zniknięcia źródła."""
    dostepne = wybierz_edycje(_get_json(f"{API}/top/all")["_embedded"]["charts"])
    brak = set(edycje) - set(dostepne)
    if brak:
        raise BledneDane(f"Radio nie podaje edycji: {sorted(brak)}")

    wynik = {nr: _get_json(f"{API}/{dostepne[nr]}/results/public") for nr in edycje}
    for nr, dane in wynik.items():
        parsuj(nr, dane)  # najpierw kontrola, dopiero potem nadpisanie kopii
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for nr, dane in wynik.items():
        (RAW_DIR / f"edycja_{nr}.json").write_text(
            json.dumps(dane, ensure_ascii=False), encoding="utf-8")
    return wynik


def wczytaj_z_plikow(edycje=EDYCJE) -> dict[int, dict]:
    return {nr: json.loads((RAW_DIR / f"edycja_{nr}.json").read_text(encoding="utf-8"))
            for nr in edycje}


# ---------- kontrola i odczyt ----------

def parsuj(nr: int, dane: dict) -> list[dict]:
    """Zamienia odpowiedź radia na listę utworów. Przy błędzie nie zgaduje, tylko przerywa."""
    try:
        utwory = [
            {
                "uuid": x["uuid"],
                "tytul": x["name"].strip(),
                "wykonawca": x["artist"].strip(),
                "rok": int(x["published"]),
                "miejsce": int(x["meta"]["position"]),
            }
            for x in dane["results"]["mainChart"]["items"]
        ]
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        raise BledneDane(f"Edycja {nr}: nieoczekiwany format danych ({e!r})") from e

    if sorted(u["miejsce"] for u in utwory) != list(range(1, LICZBA_MIEJSC + 1)):
        raise BledneDane(f"Edycja {nr}: miejsca nie tworzą pełnej listy 1-{LICZBA_MIEJSC}")
    if len({u["uuid"] for u in utwory}) != LICZBA_MIEJSC:
        raise BledneDane(f"Edycja {nr}: ten sam utwór występuje więcej niż raz")
    for u in utwory:
        if not u["tytul"] or not u["wykonawca"]:
            raise BledneDane(f"Edycja {nr}, miejsce {u['miejsce']}: brak tytułu lub wykonawcy")
        if not 1900 <= u["rok"] <= date.today().year:
            raise BledneDane(f"Edycja {nr}, miejsce {u['miejsce']}: podejrzany rok {u['rok']}")
    return utwory


# ---------- zapis ----------

def polacz_istniejace(cur, edycje: dict[int, list[dict]]) -> int:
    """Jednorazowo dopisuje identyfikator radia utworom z importu z lutego.

    Kluczem jest para (edycja, miejsce). Każda para musi wskazać ten sam utwór,
    inaczej przerywamy. Przy pustej lub już połączonej bazie nic nie robi.
    """
    cur.execute("""
        SELECT f.notowanie_id, f.pozycja, f.song_id
        FROM fact_positions f JOIN dim_songs s USING (song_id)
        WHERE s.radio357_uuid IS NULL AND f.notowanie_id > %s""", (PRZESUNIECIE_ID,))
    stare = {(n, p): song_id for n, p, song_id in cur.fetchall()}
    pary: dict[int, str] = {}
    for nr, utwory in edycje.items():
        for u in utwory:
            song_id = stare.get((nr + PRZESUNIECIE_ID, u["miejsce"]))
            if song_id is not None and pary.setdefault(song_id, u["uuid"]) != u["uuid"]:
                raise BledneDane(f"song_id {song_id} pasuje do dwóch różnych utworów radia")
    if len(set(pary.values())) != len(pary):
        raise BledneDane("Dwa utwory w bazie pasują do jednego utworu radia")
    for song_id, uuid in pary.items():
        cur.execute("UPDATE dim_songs SET radio357_uuid = %s WHERE song_id = %s", (uuid, song_id))
    return len(pary)


def polacz_z_trojka(cur, utwory: dict[str, dict]) -> int:
    """Nowy w 357 utwór mógł już być w bazie dzięki Trójce. Wtedy dopisujemy identyfikator."""
    cur.execute("SELECT radio357_uuid::text FROM dim_songs WHERE radio357_uuid IS NOT NULL")
    znane = {uuid for (uuid,) in cur.fetchall()}
    cur.execute("""
        SELECT s.song_id, a.artist_name, s.title
        FROM dim_songs s JOIN bridge_song_artist USING (song_id) JOIN dim_artists a USING (artist_id)
        WHERE s.radio357_uuid IS NULL""")
    z_trojki: dict[str, list[int]] = {}
    for song_id, wykonawca, tytul in cur.fetchall():
        z_trojki.setdefault(klucz_utworu(wykonawca, tytul), []).append(song_id)
    ile = 0
    for uuid, u in utwory.items():
        pasujace = z_trojki.get(klucz_utworu(u["wykonawca"], u["tytul"]), [])
        if uuid not in znane and len(pasujace) == 1:
            cur.execute("UPDATE dim_songs SET radio357_uuid = %s WHERE song_id = %s",
                        (uuid, pasujace.pop()))
            ile += 1
    return ile


def zapisz(conn, edycje: dict[int, list[dict]]) -> dict[str, int]:
    """Zapisuje wszystko w otwartej transakcji. Commit lub rollback robi wywołujący.

    Zwraca liczbę faktycznych zmian, więc powtórzony import daje same zera.
    """
    zmiany = dict.fromkeys(("polaczone", "utwory", "wykonawcy", "powiazania", "miejsca"), 0)
    # Jeśli utwór różni się między edycjami, wygrywa zapis z najnowszej.
    utwory = {u["uuid"]: u for nr in sorted(edycje) for u in edycje[nr]}

    with conn.cursor() as cur:
        cur.execute("SELECT notowanie_id, rok FROM dim_notowania")
        lata = dict(cur.fetchall())
        brak = [nr for nr in edycje if nr + PRZESUNIECIE_ID not in lata]
        if brak:
            raise BledneDane(f"Brak edycji {brak} w dim_notowania")

        zmiany["polaczone"] = polacz_istniejace(cur, edycje) + polacz_z_trojka(cur, utwory)

        for u in utwory.values():
            cur.execute("""
                INSERT INTO dim_songs (title, rok_wydania, radio357_uuid)
                VALUES (%(tytul)s, %(rok)s, %(uuid)s)
                ON CONFLICT (radio357_uuid) DO UPDATE
                    SET title = EXCLUDED.title, rok_wydania = EXCLUDED.rok_wydania
                    WHERE (dim_songs.title, dim_songs.rok_wydania)
                        IS DISTINCT FROM (EXCLUDED.title, EXCLUDED.rok_wydania)""", u)
            zmiany["utwory"] += cur.rowcount
            cur.execute("""
                INSERT INTO dim_artists (artist_name) VALUES (%(wykonawca)s)
                ON CONFLICT (artist_name) DO NOTHING""", u)
            zmiany["wykonawcy"] += cur.rowcount
            # Radio podaje jednego wykonawcę na utwór, więc ewentualny stary wpis zastępujemy.
            cur.execute("""
                DELETE FROM bridge_song_artist b USING dim_songs s, dim_artists a
                WHERE b.song_id = s.song_id AND b.artist_id = a.artist_id
                  AND s.radio357_uuid = %(uuid)s AND a.artist_name <> %(wykonawca)s""", u)
            cur.execute("""
                INSERT INTO bridge_song_artist (song_id, artist_id)
                SELECT s.song_id, a.artist_id FROM dim_songs s, dim_artists a
                WHERE s.radio357_uuid = %(uuid)s AND a.artist_name = %(wykonawca)s
                ON CONFLICT (song_id, artist_id) DO NOTHING""", u)
            zmiany["powiazania"] += cur.rowcount

        for nr, lista in edycje.items():
            notowanie_id = nr + PRZESUNIECIE_ID
            for u in lista:
                cur.execute("""
                    INSERT INTO fact_positions
                        (song_id, notowanie_id, rok_notowania, pozycja, punkty)
                    SELECT song_id, %s, %s, %s, %s FROM dim_songs WHERE radio357_uuid = %s
                    ON CONFLICT (song_id, notowanie_id) DO UPDATE
                        SET pozycja = EXCLUDED.pozycja, punkty = EXCLUDED.punkty
                        WHERE fact_positions.pozycja <> EXCLUDED.pozycja""",
                    (notowanie_id, lata[notowanie_id], u["miejsce"],
                     LICZBA_MIEJSC + 1 - u["miejsce"], u["uuid"]))
                zmiany["miejsca"] += cur.rowcount
            cur.execute("SELECT COUNT(*) FROM fact_positions WHERE notowanie_id = %s",
                        (notowanie_id,))
            ile = cur.fetchone()[0]
            if ile != LICZBA_MIEJSC:
                raise BledneDane(f"Edycja {nr}: po imporcie {ile} miejsc zamiast {LICZBA_MIEJSC}")
    return zmiany


def importuj(conn, surowe: dict[int, dict], proba: bool = False) -> dict[str, int]:
    """Cały import w jednej transakcji: albo zapisze się wszystko, albo nic."""
    try:
        zmiany = zapisz(conn, {nr: parsuj(nr, dane) for nr, dane in surowe.items()})
    except Exception:
        conn.rollback()
        raise
    conn.rollback() if proba else conn.commit()
    return zmiany


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description="Import Topu Radia 357 do bazy")
    ap.add_argument("--proba", action="store_true", help="pokaż zmiany bez zapisu do bazy")
    ap.add_argument("--z-plikow", action="store_true", help="użyj zapisanych odpowiedzi")
    ap.add_argument("--baza", help="inna nazwa bazy niż w .env, np. testowa")
    args = ap.parse_args()

    surowe = wczytaj_z_plikow() if args.z_plikow else pobierz()
    conn = connect(args.baza)
    try:
        zmiany = importuj(conn, surowe, proba=args.proba)
    finally:
        conn.close()
    log.info("%s: %s", "PRÓBA, nic nie zapisano" if args.proba else "Zapisano", zmiany)


if __name__ == "__main__":
    main()
