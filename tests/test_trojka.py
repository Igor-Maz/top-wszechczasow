import pytest

from src.scraper import radio357_json, trojka_import, trojka_zrodla
from src.scraper.nazwy import klucz_utworu
from tests.test_radio357_json import odpowiedz, pole

LATA = [1983, *range(1994, 2020)]


def edycje_trojki():
    """100 sztucznych utworów w 27 edycjach; ID 1-10 mają nazwy jak w sztucznym 357."""
    return {i: {
        "wykonawca": f"WYKONAWCA {i}" if i <= 10 else "PERFECT", "tytul": f"Utwór {i}",
        "rok": 1980, "album": f"Album {i}",
        "miejsca": {r: i for r in LATA if r != 1983 or i <= 85},
    } for i in range(1, 101)}


def test_klucz_pomija_nawiasy_akcenty_i_the():
    assert klucz_utworu("The Doors", "(I Can’t) Żółć!") == klucz_utworu("DOORS", "zolc")
    assert klucz_utworu("U2", "One") != klucz_utworu("Metallica", "One")


def test_lpmn_remis_bierze_miejsce_z_linku():
    def wiersz(id_, place, komorka):
        return (f"<tr onclick=\"x({{post:'id={id_}&amp;top=0&amp;place={place}'}})\"><td>{komorka}</td>"
                f"<td>—</td><td></td><td></td><td><div class='rok'>[1982]</div><div>TSA — 51</div>"
                f"<div class='plyta'>TSA</div></td></tr>")
    html = ("<table><tr><td>'83</td><td>'</td><td>Y</td><td></td><td>opis</td></tr>"
            + wiersz(7, 41, "41") + wiersz(8, 41, "") + "</table>").encode()
    wynik = trojka_zrodla.czytaj_lpmn(html)
    assert wynik[7]["miejsca"] == wynik[8]["miejsca"] == {1983: 41}
    assert (wynik[7]["wykonawca"], wynik[7]["tytul"], wynik[7]["rok"]) == ("TSA", "51", 1982)


def test_artykul_czyta_tylko_kolejne_miejsca():
    html = "<h1>26. Top</h1><p>1. Queen A<br/>2. <span>Kult</span> <span>B</span></p><p>26. Top</p>"
    assert trojka_zrodla.czytaj_artykul(html.encode()) == {1: "Queen A", 2: "Kult B"}


def test_import_laczy_z_357_i_powtorka_nic_nie_zmienia(baza):
    radio357_json.importuj(baza, {1: odpowiedz()})
    pierwszy = trojka_import.importuj(baza, edycje_trojki())
    assert pierwszy == {"polaczone_z_357": 10, "nowe": 90, "poprawione": 0, "miejsca": 26 * 100 + 85}
    assert not any(trojka_import.importuj(baza, edycje_trojki()).values())
    assert pole(baza, "SELECT COUNT(*) FROM dim_songs") == 357 + 90
    # rok wydania połączonego utworu zostaje z radia, album dochodzi z LPMN
    assert pole(baza, "SELECT rok_wydania FROM dim_songs WHERE lpmn_id = 1") == 1961
    assert pole(baza, "SELECT album FROM dim_songs WHERE lpmn_id = 1") == "Album 1"
    assert pole(baza, "SELECT kraj FROM dim_artists WHERE artist_name = 'Perfect'") == "Polska"
    # ponowny import 357 niczego nie dubluje ani nie psuje
    assert not any(radio357_json.importuj(baza, {1: odpowiedz()}).values())


def test_nowosc_w_357_laczy_sie_z_utworem_z_trojki(baza):
    trojka_import.importuj(baza, {
        i: {**u, "wykonawca": "PERFECT"} for i, u in edycje_trojki().items()})
    dane = odpowiedz()
    dane["results"]["mainChart"]["items"][0].update(artist="Perfect", name="Utwór 5")
    assert radio357_json.importuj(baza, {1: dane})["polaczone"] == 1
    assert pole(baza, "SELECT COUNT(*) FROM dim_songs") == 100 + 356


def test_punkty_i_ranking_osobno_dla_kazdego_radia(baza):
    trojka_import.importuj(baza, {
        i: {**u, "wykonawca": "PERFECT"} for i, u in edycje_trojki().items()})
    radio357_json.importuj(baza, {1: odpowiedz()})
    assert pole(baza, """SELECT COUNT(*) FROM fact_positions JOIN dim_notowania USING (notowanie_id)
                         WHERE punkty <> liczba_miejsc + 1 - pozycja""") == 0
    assert pole(baza, "SELECT COUNT(*) FROM vw_artist_ranking WHERE artist_name = 'Perfect'") == 1


def test_luka_na_liscie_zatrzymuje_import(baza):
    utwory = edycje_trojki()
    del utwory[50]["miejsca"][2001]
    with pytest.raises(trojka_zrodla.BledneDane, match="2001"):
        trojka_import.importuj(baza, utwory)
    assert pole(baza, "SELECT COUNT(*) FROM fact_positions") == 0


def test_nieznany_wykonawca_zatrzymuje_import(baza):
    utwory = {i: {**u, "wykonawca": "PERFECT"} for i, u in edycje_trojki().items()}
    utwory[50]["wykonawca"] = "NIEZNANY ZESPÓŁ"
    with pytest.raises(trojka_zrodla.BledneDane, match="NIEZNANY"):
        trojka_import.importuj(baza, utwory)
