"""Import Trójkowego Topu Wszech Czasów (27 edycji, 1983-2019) do PostgreSQL.

    python -m src.scraper.trojka_import            zapisz do bazy
    python -m src.scraper.trojka_import --proba    pokaż zmiany bez zapisu
"""
import argparse
import logging
from collections import defaultdict

from src.db import connect
from src.scraper import trojka_zrodla as zrodla
from src.scraper.nazwy import klucz, klucz_utworu

log = logging.getLogger(__name__)
ORIGIN = "Program Trzeci Polskiego Radia"

# Te same nagrania zapisane inaczej przez LPMN i Radio 357, sprawdzone ręcznie:
# {id LPMN: (wykonawca, tytuł) z Radia 357}
TE_SAME_UTWORY = {
    919: ("John Lennon", "Imagine"),
    1484: ("Pink Floyd", "Another Brick in the Wall Part II"),
    1274: ("Mike Oldfield & Maggie Reilly", "Moonlight Shadow"),
    1720: ("Simon And Garfunkel", "The Sound of Silence"),
    210: ("Bob Marley", "No Woman, No Cry"),
    1521: ("Prince", "Purple Rain"),
    867: ("Janis Joplin", "Piece of My Heart"),
    868: ("Janis Joplin", "Summertime"),
    1470: ("Peter Gabriel & Kate Bush", "Don't Give Up"),
    407: ("David Bowie & Pat Metheny", "This Is Not America"),
    1276: ("Mike Oldfield", "Tubular Bells"),
}

# LPMN zapisuje wykonawców wersalikami. Polscy wykonawcy dostają też kraj.
POLSCY = [
    "Perfect", "Republika", "Maanam", "TSA", "Lombard", "Lady Pank", "Urszula", "Budka Suflera",
    "Universe", "Zbigniew Hołdys", "Oddział Zamknięty", "Turbo", "Czesław Niemen", "Myslovitz",
    "Voo Voo", "Kult", "Wilki", "Marek Grechuta", "Kazik", "Varius Manx", "Obywatel G.C.",
    "Aya RL", "Dżem", "Raz, Dwa, Trzy", "Breakout", "Tadeusz Woźniak", "Sztywny Pal Azji",
    "T.Love", "Hey", "Coma", "Chłopcy z Placu Broni", "Klaus Mitffoch",
    "Jacek Kaczmarski, Przemysław Gintrowski, Zbigniew Łapiński", "Grzegorz Turnau",
    "Hey & Edyta Bartosiewicz", "Edyta Bartosiewicz", "IRA", "Starsi Panowie", "Edyta Górniak",
    "De Mono",
]
ZAGRANICZNI = [
    "Sex Pistols", "Robert Plant", "Plastic Ono Band", "Judas Priest", "Yazoo", "The Stranglers",
    "Kiss", "Spandau Ballet", "Wishbone Ash", "Thin Lizzy", "The Who", "Van Halen", "UK",
    "Lynyrd Skynyrd", "Jethro Tull", "Scott McKenzie", "Greg Lake", "Soul Asylum", "Mariah Carey",
    "Focus", "Cat Stevens", "Don McLean", "George Harrison", "Al Stewart", "Free",
    "Roger Hodgson", "Mr. Mister", "U8",
]
INNE_NAZWY = {
    "MICHAEL JACKSON FEAT. SPECIAL GUITAR PERFORMANCE BY SLASH": "Michael Jackson",
}


def nazwa_wykonawcy(z_lpmn: str, znani: dict[str, str]) -> str:
    """Pisownia z Radia 357, a jeśli wykonawcy tam nie ma, to z list powyżej."""
    nazwa = INNE_NAZWY.get(z_lpmn, z_lpmn)
    try:
        return znani[klucz(nazwa)]
    except KeyError:
        raise zrodla.BledneDane(f"Dopisz pisownię wykonawcy: {z_lpmn}") from None


def nazwa_tytulu(z_lpmn: str) -> str:
    return z_lpmn.split(" (including ")[0].replace("’", "'")


def sprawdz_edycje(utwory: dict[int, dict], dlugosci: dict[int, int]):
    """Każda edycja musi mieć miejsca od 1 do końca listy. Remisy są dozwolone, luki nie."""
    miejsca = defaultdict(set)
    for u in utwory.values():
        for rok, miejsce in u["miejsca"].items():
            miejsca[rok].add(miejsce)
    if set(miejsca) != set(dlugosci):
        raise zrodla.BledneDane(f"Inne lata niż w bazie: {set(miejsca) ^ set(dlugosci)}")
    for rok, zbior in miejsca.items():
        if zbior != set(range(1, dlugosci[rok] + 1)):
            raise zrodla.BledneDane(f"Edycja {rok}: lista miejsc ma luki lub złą długość")


def zapisz(conn, utwory: dict[int, dict]) -> dict[str, int]:
    """Zapis w otwartej transakcji. Zwraca liczbę zmian; powtórka daje same zera."""
    zmiany = dict.fromkeys(("polaczone_z_357", "nowe", "poprawione", "miejsca"), 0)
    with conn.cursor() as cur:
        cur.execute("SELECT rok, notowanie_id, liczba_miejsc FROM dim_notowania WHERE origin = %s",
                    (ORIGIN,))
        edycje = {rok: (id_, dlugosc) for rok, id_, dlugosc in cur.fetchall()}
        sprawdz_edycje(utwory, {rok: d for rok, (_, d) in edycje.items()})

        cur.execute("""
            SELECT s.song_id, s.title, a.artist_name, s.lpmn_id, s.radio357_uuid IS NOT NULL
            FROM dim_songs s JOIN bridge_song_artist USING (song_id)
            JOIN dim_artists a USING (artist_id)""")
        w_bazie = cur.fetchall()
        po_lpmn = {lpmn: (song_id, z_357) for song_id, _, _, lpmn, z_357 in w_bazie if lpmn}
        z_radia = defaultdict(list)
        for song_id, tytul, wykonawca, lpmn, z_357 in w_bazie:
            if z_357 and not lpmn:
                z_radia[klucz_utworu(wykonawca, tytul)].append(song_id)
        znani = {klucz(n): n for n in POLSCY + ZAGRANICZNI}
        znani.update({klucz(w): w for _, _, w, _, z_357 in w_bazie if z_357})

        for lpmn_id, u in utwory.items():
            if lpmn_id in po_lpmn:
                song_id, z_357 = po_lpmn[lpmn_id]
            else:
                nazwy = TE_SAME_UTWORY.get(lpmn_id, (u["wykonawca"], u["tytul"]))
                pasujace = z_radia.get(klucz_utworu(*nazwy), [])
                if len(pasujace) > 1:
                    raise zrodla.BledneDane(f"Kilka utworów 357 pasuje do {nazwy}")
                song_id, z_357 = (pasujace.pop(), True) if pasujace else (None, False)
                if song_id is None and lpmn_id in TE_SAME_UTWORY and z_radia:
                    raise zrodla.BledneDane(f"Brak w 357 utworu {nazwy}")
                if song_id:
                    zmiany["polaczone_z_357"] += 1

            if z_357:
                # Tytuł, wykonawca i rok pochodzą z radia. Z LPMN bierzemy tylko brakujący album,
                # bo albumy w bazie są sprawdzone ręcznie (kraje_albumy.py).
                cur.execute("""
                    UPDATE dim_songs SET lpmn_id = %s, album = COALESCE(album, %s) WHERE song_id = %s
                    AND (lpmn_id, album) IS DISTINCT FROM (%s, COALESCE(album, %s))""",
                    (lpmn_id, u["album"], song_id, lpmn_id, u["album"]))
            else:
                wykonawca = nazwa_wykonawcy(u["wykonawca"], znani)
                kraj = "Polska" if wykonawca in POLSCY else None
                pola = (nazwa_tytulu(u["tytul"]), u["rok"], u["album"])
                if song_id is None:
                    cur.execute("""
                        INSERT INTO dim_songs (title, rok_wydania, album, lpmn_id)
                        VALUES (%s, %s, %s, %s) RETURNING song_id""", (*pola, lpmn_id))
                    song_id = cur.fetchone()[0]
                    cur.execute("""
                        INSERT INTO dim_artists (artist_name, kraj) VALUES (%s, %s)
                        ON CONFLICT (artist_name) DO NOTHING""", (wykonawca, kraj))
                    cur.execute("""
                        INSERT INTO bridge_song_artist (song_id, artist_id)
                        SELECT %s, artist_id FROM dim_artists WHERE artist_name = %s""",
                        (song_id, wykonawca))
                    zmiany["nowe"] += 1
                else:
                    cur.execute("""
                        UPDATE dim_songs SET title = %s, rok_wydania = %s,
                            album = COALESCE(album, %s)
                        WHERE song_id = %s AND (title, rok_wydania, album)
                            IS DISTINCT FROM (%s, %s, COALESCE(album, %s))""",
                        (*pola, song_id, *pola))
                    zmiany["poprawione"] += cur.rowcount

            for rok, miejsce in u["miejsca"].items():
                notowanie_id, dlugosc = edycje[rok]
                cur.execute("""
                    INSERT INTO fact_positions
                        (song_id, notowanie_id, rok_notowania, pozycja, punkty)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (song_id, notowanie_id) DO UPDATE
                        SET pozycja = EXCLUDED.pozycja, punkty = EXCLUDED.punkty
                        WHERE fact_positions.pozycja <> EXCLUDED.pozycja""",
                    (song_id, notowanie_id, rok, miejsce, dlugosc + 1 - miejsce))
                zmiany["miejsca"] += cur.rowcount

        oczekiwane = sum(len(u["miejsca"]) for u in utwory.values())
        cur.execute("""SELECT COUNT(*) FROM fact_positions JOIN dim_notowania USING (notowanie_id)
                       WHERE origin = %s""", (ORIGIN,))
        if (ile := cur.fetchone()[0]) != oczekiwane:
            raise zrodla.BledneDane(f"Po imporcie {ile} miejsc zamiast {oczekiwane}")
    return zmiany


def importuj(conn, utwory: dict[int, dict], proba: bool = False) -> dict[str, int]:
    """Cały import w jednej transakcji: albo zapisze się wszystko, albo nic."""
    try:
        zmiany = zapisz(conn, utwory)
    except Exception:
        conn.rollback()
        raise
    conn.rollback() if proba else conn.commit()
    return zmiany


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description="Import Trójkowego Topu do bazy")
    ap.add_argument("--proba", action="store_true", help="pokaż zmiany bez zapisu do bazy")
    ap.add_argument("--baza", help="inna nazwa bazy niż w .env, np. testowa")
    args = ap.parse_args()

    zrodla.pobierz_brakujace()
    utwory = zrodla.wczytaj()
    conn = connect(args.baza)
    try:
        zmiany = importuj(conn, utwory, proba=args.proba)
    finally:
        conn.close()
    log.info("%s: %s", "PRÓBA, nic nie zapisano" if args.proba else "Zapisano", zmiany)


if __name__ == "__main__":
    main()
