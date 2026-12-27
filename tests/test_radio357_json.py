import copy
import uuid

import pytest

from src.scraper import radio357_json as r


def odpowiedz(przesun=0):
    """Sztuczna edycja: 357 utworów, miejsca opcjonalnie przesunięte."""
    items = [{
        "uuid": str(uuid.UUID(int=i)), "name": f"Utwór {i}", "artist": f"Wykonawca {i % 200}",
        "published": str(1960 + i % 60), "meta": {"position": (i - 1 + przesun) % 357 + 1},
    } for i in range(1, 358)]
    return {"results": {"mainChart": {"items": items}}}


def pole(conn, sql):
    with conn.cursor() as cur:
        cur.execute(sql)
        return cur.fetchone()[0]


def test_wybiera_tylko_podstawowe_topy():
    nazwy = ["1. Top Radia 357", "6. Polski Top Radia 357", "2. Metal Top Radia 357",
             "Top Queen Radia 357", "Top Depeche Mode"]
    assert r.wybierz_edycje([{"name": n, "uuid": n} for n in nazwy]) == {1: "1. Top Radia 357"}


@pytest.mark.parametrize("psuj", [
    lambda i: i.pop(),
    lambda i: i[0]["meta"].update(position=2),
    lambda i: i[0].update(uuid=i[1]["uuid"]),
    lambda i: i[0].update(artist=" "),
    lambda i: i[0].update(published=None),
    lambda i: i[0].update(published="1066"),
], ids=["brak pozycji", "powtórzone miejsce", "powtórzony utwór", "brak wykonawcy",
        "brak roku", "zły rok"])
def test_bledne_dane_zatrzymuja_import(psuj):
    dane = odpowiedz()
    psuj(dane["results"]["mainChart"]["items"])
    with pytest.raises(r.BledneDane):
        r.parsuj(1, dane)


def test_import_i_powtorka_bez_zmian(baza):
    dane = {1: odpowiedz(), 2: odpowiedz(przesun=10)}
    pierwszy = r.importuj(baza, dane)
    assert pierwszy == {"polaczone": 0, "utwory": 357, "wykonawcy": 200,
                        "powiazania": 357, "miejsca": 714}
    assert not any(r.importuj(baza, dane).values())
    assert pole(baza, "SELECT COUNT(*) FROM fact_positions WHERE punkty <> 358 - pozycja") == 0
    assert pole(baza, "SELECT dekada FROM dim_songs WHERE rok_wydania = 1975 LIMIT 1") == "1970-1979"


def test_ten_sam_tytul_to_dwa_utwory(baza):
    dane = odpowiedz()
    for i, wykonawca in enumerate(("U2", "Metallica")):
        dane["results"]["mainChart"]["items"][i].update(name="One", artist=wykonawca)
    r.importuj(baza, {1: dane})
    assert pole(baza, "SELECT COUNT(*) FROM dim_songs WHERE title = 'One'") == 2
    assert pole(baza, """SELECT COUNT(DISTINCT total_points) FROM vw_artist_ranking
                         WHERE artist_name IN ('U2', 'Metallica')""") == 2


def test_proba_niczego_nie_zapisuje(baza):
    assert r.importuj(baza, {1: odpowiedz()}, proba=True)["miejsca"] == 357
    assert pole(baza, "SELECT COUNT(*) FROM dim_songs") == 0


def test_blad_w_drugiej_edycji_cofa_calosc(baza):
    r.importuj(baza, {1: odpowiedz()})
    obca = copy.deepcopy(odpowiedz())
    obca["results"]["mainChart"]["items"][0]["uuid"] = str(uuid.UUID(int=999))
    with pytest.raises(r.BledneDane):  # w edycji 1 byłoby 358 utworów
        r.importuj(baza, {1: obca})
    assert pole(baza, "SELECT COUNT(*) FROM dim_songs") == 357


def test_poprawka_zrodla_aktualizuje_dane(baza):
    dane = odpowiedz()
    r.importuj(baza, {1: dane})
    dane["results"]["mainChart"]["items"][0].update(artist="Nowa nazwa", published="1999")
    zmiany = r.importuj(baza, {1: dane})
    assert (zmiany["utwory"], zmiany["wykonawcy"], zmiany["powiazania"]) == (1, 1, 1)
    assert pole(baza, "SELECT COUNT(*) FROM bridge_song_artist") == 357
