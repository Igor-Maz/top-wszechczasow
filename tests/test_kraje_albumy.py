import pytest

from src.scraper import kraje_albumy, trojka_import
from tests.test_radio357_json import pole
from tests.test_trojka import edycje_trojki


def test_pliki_korekt_sa_poprawne():
    kraje = kraje_albumy.wczytaj(kraje_albumy.KOREKTY / "kraje.csv")
    albumy = kraje_albumy.wczytaj(kraje_albumy.KOREKTY / "albumy.csv")
    assert len(kraje) >= 324 and len(albumy) >= 649
    assert {w for w, _, _ in albumy} == {w for w, _ in kraje}


def test_korekta_przetrwa_ponowny_import_trojki(baza):
    utwory = {i: {**u, "wykonawca": "PERFECT"} for i, u in edycje_trojki().items()}
    trojka_import.importuj(baza, utwory)
    dane = [("Perfect", "Polska")], [("Perfect", "Utwór 5", "UNU")]
    assert kraje_albumy.zapisz(baza, *dane) == {"kraje": 0, "albumy": 1}
    assert not any(kraje_albumy.zapisz(baza, *dane).values())
    baza.commit()
    assert not any(trojka_import.importuj(baza, utwory).values())
    assert pole(baza, "SELECT album FROM dim_songs WHERE title = 'Utwór 5'") == "UNU"


def test_literowka_w_csv_zatrzymuje_zapis(baza):
    with pytest.raises(ValueError, match="Perfekt"):
        kraje_albumy.zapisz(baza, [("Perfekt", "Polska")], [])


def test_pusty_plik_puste_pole_i_powtorka_to_blad(tmp_path):
    plik = tmp_path / "k.csv"
    for tresc in ("wykonawca;kraj\n", "wykonawca;kraj\nHey;\n", "wykonawca;kraj\nHey;Polska\nHey;Korea\n"):
        plik.write_text(tresc, encoding="utf-8")
        with pytest.raises(ValueError):
            kraje_albumy.wczytaj(plik)
