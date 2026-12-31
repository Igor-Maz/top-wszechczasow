"""Buduje stronę: jeden plik HTML z danymi z bazy w środku, w dwóch wersjach.

    python -m src.strona.buduj

build/index.html            na własną stronę, ▶ otwiera odtwarzacz Apple Music
build/index-artefakt.html   do artefaktu Claude, ▶ otwiera YouTube, bo artefakt blokuje obce odtwarzacze

Poza ▶, tytułem i opisem karty obie wersje są identyczne.

W trakcie 6. Topu dokłada zatwierdzone miejsca z data/top6/zatwierdzone.csv. Bez tego pliku
albo gdy edycja jest już w bazie, strona nie ma trybu na żywo.
"""
import csv
import json
import logging
from datetime import datetime
from pathlib import Path

from src.db import connect
from src.top6 import lista

log = logging.getLogger(__name__)
SZABLON = Path(__file__).with_name("szablon.html")
WYNIK = Path("build/index.html")
APPLE = Path(__file__).parents[1] / "odsluch/apple.csv"
TYTUL = "<title>Top Topów Wszech Czasów</title>"
TYTUL_ARTEFAKTU = "<title>TopTopów_draft_v1.4</title>\n" + (
    '<meta name="claude:search" content="Wyszukiwarka i rankingi Topu Wszech Czasów: Radio 357 (2021-2025) '
    "i Trójka (1983-2019). Po wpisaniu tytułu lub wykonawcy pokazuje miejsca piosenki we wszystkich edycjach "
    "na wykresie, z przyciskiem do YouTube. Edycje mają pełną listę, nowości, powroty i skoki, a rankingi "
    "obejmują piosenki, wykonawców, kraje, albumy i dekady. Grafitowe tło, a kolor zmienia się z zakładką: "
    'pomarańczowy, różowy, fioletowy.">')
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



def odtwarzacze(utwory: list[list]) -> dict:
    """Adresy z listy dopasowań. Rzuca błąd, gdy numer w pliku należy do innego utworu w bazie."""
    znane, adresy = {u[0]: (u[2], u[1]) for u in utwory}, {}
    with APPLE.open(encoding="utf-8-sig", newline="") as f:
        for w in csv.DictReader(f, delimiter=";"):
            if znane.get(int(w["song_id"])) != (w["wykonawca"], w["tytul"]):
                raise ValueError(f"Inny utwór w bazie: {w['song_id']} {w['wykonawca']} - {w['tytul']}")
            if w["adres"]:
                if not w["adres"].startswith("pl/album/") or "?i=" not in w["adres"]:
                    raise ValueError(f"Zły adres: {w['adres']}")
                adresy[w["song_id"]] = w["adres"]
    return {"apple": adresy}


def wersje(szablon: str, utwory: list[list], zywo: dict | None = None) -> tuple[str, str]:
    """Strona z odtwarzaczem Apple i ta sama strona do artefaktu, z YouTube."""
    if szablon.count(TYTUL) != 1:
        raise ValueError("Szablon musi mieć tytuł strony dokładnie raz")
    return (zloz(szablon, utwory, zywo, odtwarzacze(utwory)),
            zloz(szablon.replace(TYTUL, TYTUL_ARTEFAKTU), utwory, zywo))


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
    strona, artefakt = wersje(SZABLON.read_text(encoding="utf-8"), utwory, zywo)
    WYNIK.write_text(strona, encoding="utf-8")
    WYNIK.with_name(WYNIK.stem + "-artefakt.html").write_text(artefakt, encoding="utf-8")
    log.info("%s: %d utworów, %d KB, na żywo: %d miejsc", WYNIK, len(utwory),
             WYNIK.stat().st_size // 1024, len(zywo["m"]) if zywo else 0)


if __name__ == "__main__":
    main()
