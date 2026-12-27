"""Buduje stronę dla rodziny: jeden plik HTML z danymi z bazy w środku.

    python -m src.strona.buduj      zapisuje build/index.html
"""
import json
import logging
from pathlib import Path

from src.db import connect

log = logging.getLogger(__name__)
SZABLON = Path(__file__).with_name("szablon.html")
WYNIK = Path("build/index.html")
ZNACZNIK = "__DANE__"


def pobierz(conn) -> list[list]:
    """Wiersz na utwór: [id, tytuł, wykonawca, rok, album, czy polski, {rok edycji: miejsce}]."""
    with conn.cursor() as cur:
        cur.execute("""
            SELECT s.song_id, s.title, a.artist_name, s.rok_wydania, COALESCE(s.album, ''),
                   (a.kraj IS NOT DISTINCT FROM 'Polska')::int,
                   json_object_agg(n.rok, fp.pozycja ORDER BY n.rok)
            FROM fact_positions fp
            JOIN dim_notowania n USING (notowanie_id)
            JOIN dim_songs s USING (song_id)
            JOIN bridge_song_artist USING (song_id)
            JOIN dim_artists a USING (artist_id)
            GROUP BY s.song_id, a.artist_id
            ORDER BY s.song_id""")
        return [list(w) for w in cur.fetchall()]


def zloz(szablon: str, utwory: list[list]) -> str:
    if szablon.count(ZNACZNIK) != 1:
        raise ValueError(f"Szablon musi zawierać {ZNACZNIK} dokładnie raz")
    dane = json.dumps(utwory, ensure_ascii=False, separators=(",", ":"))
    # "<" w danych mógłby zamknąć znacznik <script>
    return szablon.replace(ZNACZNIK, dane.replace("<", "\\u003c"))


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    conn = connect()
    try:
        utwory = pobierz(conn)
    finally:
        conn.close()
    WYNIK.parent.mkdir(exist_ok=True)
    WYNIK.write_text(zloz(SZABLON.read_text(encoding="utf-8"), utwory), encoding="utf-8")
    log.info("%s: %d utworów, %d KB", WYNIK, len(utwory), WYNIK.stat().st_size // 1024)


if __name__ == "__main__":
    main()
