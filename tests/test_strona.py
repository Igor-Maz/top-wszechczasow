import json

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
    html = buduj.zloz("<script>__DANE__</script>", [[1, "</script><b>Zażółć"]])
    assert html.count("</script>") == 1
    assert json.loads(html[8:-9]) == [[1, "</script><b>Zażółć"]]


def test_szablon_ma_jedno_miejsce_na_dane():
    assert buduj.zloz(buduj.SZABLON.read_text(encoding="utf-8"), [])
    with pytest.raises(ValueError):
        buduj.zloz("brak", [])
