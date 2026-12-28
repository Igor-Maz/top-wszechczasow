"""Wpisuje do bazy sprawdzone ręcznie kraje wykonawców i albumy z db/korekty.

    python -m src.scraper.kraje_albumy            zapisz do bazy
    python -m src.scraper.kraje_albumy --proba    pokaż zmiany bez zapisu

Poprawkę wpisuje się w pliku CSV, a nie w bazie. Wtedy przetrwa każdy ponowny import.
"""
import argparse
import csv
import logging
from pathlib import Path

from src.db import connect

log = logging.getLogger(__name__)
KOREKTY = Path("db/korekty")


def wczytaj(plik: Path) -> list[tuple[str, ...]]:
    """Wiersze CSV bez nagłówka. Pusty plik, puste pole lub powtórzony klucz to błąd."""
    with plik.open(encoding="utf-8-sig", newline="") as f:
        wiersze = [tuple(p.strip() for p in w) for w in csv.reader(f, delimiter=";") if w][1:]
    if not wiersze:
        raise ValueError(f"{plik.name}: brak wierszy")
    for w in wiersze:
        if not all(w):
            raise ValueError(f"{plik.name}: puste pole w wierszu {w}")
    if len({w[:-1] for w in wiersze}) != len(wiersze):
        raise ValueError(f"{plik.name}: powtórzony wiersz")
    return wiersze


def zapisz(conn, kraje: list[tuple], albumy: list[tuple]) -> dict[str, int]:
    """Zapis w otwartej transakcji. Powtórka daje zero zmian."""
    zmiany = {"kraje": 0, "albumy": 0}
    with conn.cursor() as cur:
        cur.execute("SELECT artist_name FROM dim_artists")
        wykonawcy = {w for w, in cur.fetchall()}
        cur.execute("""SELECT artist_name, title, song_id FROM dim_songs
                       JOIN bridge_song_artist USING (song_id) JOIN dim_artists USING (artist_id)""")
        utwory = {(w, t): id_ for w, t, id_ in cur.fetchall()}
        nieznane = [w for w, _ in kraje if w not in wykonawcy]
        nieznane += [(w, t) for w, t, _ in albumy if (w, t) not in utwory]
        if nieznane:
            raise ValueError(f"Tych pozycji z CSV nie ma w bazie: {nieznane}")

        for wykonawca, kraj in kraje:
            cur.execute("""UPDATE dim_artists SET kraj = %s
                           WHERE artist_name = %s AND kraj IS DISTINCT FROM %s""",
                        (kraj, wykonawca, kraj))
            zmiany["kraje"] += cur.rowcount
        for wykonawca, tytul, album in albumy:
            cur.execute("""UPDATE dim_songs SET album = %s
                           WHERE song_id = %s AND album IS DISTINCT FROM %s""",
                        (album, utwory[wykonawca, tytul], album))
            zmiany["albumy"] += cur.rowcount
    return zmiany


def braki(conn) -> tuple[list[str], list[str]]:
    """Wykonawcy bez kraju i utwory bez albumu, np. nowości po imporcie kolejnej edycji."""
    with conn.cursor() as cur:
        cur.execute("SELECT artist_name FROM dim_artists WHERE kraj IS NULL ORDER BY 1")
        kraje = [w for w, in cur.fetchall()]
        cur.execute("""SELECT artist_name || ' - ' || title FROM dim_songs
                       JOIN bridge_song_artist USING (song_id) JOIN dim_artists USING (artist_id)
                       WHERE album IS NULL ORDER BY 1""")
        return kraje, [u for u, in cur.fetchall()]


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description="Kraje i albumy z db/korekty do bazy")
    ap.add_argument("--proba", action="store_true", help="pokaż zmiany bez zapisu do bazy")
    ap.add_argument("--baza", help="inna nazwa bazy niż w .env, np. testowa")
    args = ap.parse_args()

    kraje, albumy = wczytaj(KOREKTY / "kraje.csv"), wczytaj(KOREKTY / "albumy.csv")
    conn = connect(args.baza)
    try:
        # Wyjątek przed commit() zamyka połączenie, więc nic się nie zapisze
        zmiany = zapisz(conn, kraje, albumy)
        bez_kraju, bez_albumu = braki(conn)
        conn.rollback() if args.proba else conn.commit()
    finally:
        conn.close()
    log.info("%s: %s", "PRÓBA, nic nie zapisano" if args.proba else "Zapisano", zmiany)
    if bez_kraju or bez_albumu:
        log.warning("Do uzupełnienia w CSV. Kraj: %s. Album: %s", bez_kraju, bez_albumu)


if __name__ == "__main__":
    main()
