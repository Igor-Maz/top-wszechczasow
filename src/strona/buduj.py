"""Buduje stronę dla rodziny: jeden plik HTML z danymi z bazy w środku.

    python -m src.strona.buduj      zapisuje build/index.html

W trakcie 6. Topu dokłada zatwierdzone miejsca z data/top6/zatwierdzone.csv. Bez tego pliku
albo gdy edycja jest już w bazie, strona nie ma trybu na żywo.
"""
import json
import logging
from datetime import datetime
from pathlib import Path

from src.db import connect
from src.top6 import lista

log = logging.getLogger(__name__)
SZABLON = Path(__file__).with_name("szablon.html")
WYNIK = Path("build/index.html")
ZNACZNIK = "__DANE__"
ZNACZNIK_ZYWO = "__NA_ZYWO__"
ZNACZNIK_ODSLUCH = "__ODSLUCH__"


def pobierz(conn) -> list[list]:
    """Wiersz na utwór: [id, tytuł, wykonawca, rok, album, kraj wykonawcy, {rok edycji: miejsce}]."""
    with conn.cursor() as cur:
        cur.execute("""
            SELECT s.song_id, s.title, a.artist_name, s.rok_wydania, COALESCE(s.album, ''),
                   COALESCE(a.kraj, ''),
                   json_object_agg(n.rok, fp.pozycja ORDER BY n.rok)
            FROM fact_positions fp
            JOIN dim_notowania n USING (notowanie_id)
            JOIN dim_songs s USING (song_id)
            JOIN bridge_song_artist USING (song_id)
            JOIN dim_artists a USING (artist_id)
            GROUP BY s.song_id, a.artist_id
            ORDER BY s.song_id""")
        return [list(w) for w in cur.fetchall()]


def na_zywo(utwory: list[list], zatwierdzone: list[dict], stan: datetime) -> dict | None:
    """Miejsca z trwającego Topu: [id albo 0, miejsce, tytuł, wykonawca, rok albo null]."""
    if not zatwierdzone or any(str(lista.ROK) in u[6] for u in utwory):
        return None
    katalog = lista.Katalog([lista.Utwor(u[0], u[1], u[2], u[3]) for u in utwory])
    miejsca = []
    for w in zatwierdzone:
        u = katalog.dokladnie(w["wykonawca"], w["tytul"])
        miejsca.append([u.id if u else 0, int(w["miejsce"]), w["tytul"], w["wykonawca"],
                        int(w["rok"]) if w["rok"] else None])
    return {"rok": lista.ROK, "stan": stan.strftime("%Y-%m-%dT%H:%M"), "m": miejsca}


def zloz(szablon: str, utwory: list[list], zywo: dict | None = None,
         odsluch: dict | None = None) -> str:
    for znacznik, dane in ((ZNACZNIK, utwory), (ZNACZNIK_ZYWO, zywo), (ZNACZNIK_ODSLUCH, odsluch)):
        if szablon.count(znacznik) != 1:
            raise ValueError(f"Szablon musi zawierać {znacznik} dokładnie raz")
        tekst = json.dumps(dane, ensure_ascii=False, separators=(",", ":"))
        # "<" w danych mógłby zamknąć znacznik <script>
        szablon = szablon.replace(znacznik, tekst.replace("<", "\\u003c"))
    return szablon


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    conn = connect()
    try:
        utwory = pobierz(conn)
    finally:
        conn.close()
    WYNIK.parent.mkdir(exist_ok=True)
    plik = lista.FOLDER / "zatwierdzone.csv"
    # Godzina ostatniej akceptacji, a nie budowania strony
    stan = datetime.fromtimestamp(plik.stat().st_mtime) if plik.exists() else datetime.now()
    zywo = na_zywo(utwory, lista.czytaj_csv(plik), stan)
    WYNIK.write_text(zloz(SZABLON.read_text(encoding="utf-8"), utwory, zywo), encoding="utf-8")
    log.info("%s: %d utworów, %d KB, na żywo: %d miejsc", WYNIK, len(utwory),
             WYNIK.stat().st_size // 1024, len(zywo["m"]) if zywo else 0)


if __name__ == "__main__":
    main()
