import json
import re

import pytest

from src.scraper import radio357_json
from src.strona import buduj
from tests.test_radio357_json import odpowiedz


def test_dane_strony_maja_wszystkie_miejsca(baza):
    radio357_json.importuj(baza, {1: odpowiedz()})
    utwory = buduj.pobierz(baza)
    assert len(utwory) == 357
    assert sorted(u[6]["2021"] for u in utwory) == list(range(1, 358))


def test_dane_nie_moga_zamknac_skryptu():
    html = buduj.zloz("<script>__DANE__</script>__NA_ZYWO____ODSLUCH__", [[1, "</script><b>Zażółć"]])
    assert html.count("</script>") == 1
    assert json.loads(html[8:-17]) == [[1, "</script><b>Zażółć"]]


def test_szablon_ma_jedno_miejsce_na_dane():
    assert buduj.zloz(buduj.SZABLON.read_text(encoding="utf-8"), [])
    with pytest.raises(ValueError):
        buduj.zloz("brak", [])


def test_kazdy_kraj_ma_nazwe_angielska():
    """Nowy kraj w korektach bez tłumaczenia pokazałby się po polsku w wersji angielskiej."""
    import csv
    import re
    from pathlib import Path

    szablon = Path("src/strona/szablon.html").read_text(encoding="utf-8")
    mapa = re.search(r"KRAJE_EN=\{(.*?)\}", szablon).group(1)
    znane = set(re.findall(r"'([^']+)':'", mapa))
    with open("db/korekty/kraje.csv", encoding="utf-8-sig", newline="") as f:
        kraje = {w["kraj"] for w in csv.DictReader(f, delimiter=";") if w["kraj"]}
    assert len(kraje) >= 20
    assert kraje <= znane
def test_top_wielka_litera():
    """Autor pisze Top wielką literą. Angielskie „the top hundred" i kod zostają."""
    szablon = buduj.SZABLON.read_text(encoding="utf-8")
    assert re.findall(r"(?<![\w#.\-])top(?:u|ie|ach|ów|y|em|om)(?!\w)", szablon) == []
    assert re.findall(r"(?:ten|jest|Pierwszy|Wcześniejszy|Późniejszy|jeden|Ostatni) top\b|\btop za\b", szablon) == []
