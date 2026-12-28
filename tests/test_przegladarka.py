"""Klikanie po stronie w prawdziwej przeglądarce (Edge z Windows), na telefonie i komputerze.

Dane pochodzą z właściwej bazy, tylko do odczytu.
"""
import re

import pytest
from playwright.sync_api import expect, sync_playwright

from src.db import connect
from src.strona import buduj

EKRANY = {"telefon": (360, 740), "komputer": (1280, 850)}
CZERWONY, ROZOWY, POMARANCZOWY = "rgb(255, 75, 75)", "rgb(255, 95, 174)", "rgb(255, 122, 26)"


@pytest.fixture(scope="module")
def adres(tmp_path_factory):
    conn = connect()
    try:
        html = buduj.zloz(buduj.SZABLON.read_text(encoding="utf-8"), buduj.pobierz(conn))
    finally:
        conn.close()
    plik = tmp_path_factory.mktemp("strona") / "index.html"
    plik.write_text(html, encoding="utf-8")
    return plik.as_uri()


@pytest.fixture(scope="module")
def przegladarka():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        yield b
        b.close()


@pytest.fixture(params=EKRANY)
def strona(request, przegladarka, adres):
    w, h = EKRANY[request.param]
    ctx = przegladarka.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
    ctx.route(re.compile("^https?://"), lambda r: r.abort())  # test nie zależy od internetu
    page = ctx.new_page()
    page.set_default_timeout(5000)
    bledy = []
    page.on("pageerror", lambda e: bledy.append(str(e)))
    page.goto(adres)
    page.telefon = request.param == "telefon"
    yield page
    ctx.close()
    assert bledy == []


def zamknij_powitanie(page):
    page.locator("#pop-x").click()


def kolor(page, css, pole="color"):
    return page.locator(css).first.evaluate(f"e => getComputedStyle(e).{pole}")


def test_pierwsze_wejscie_pokazuje_o_stronie_z_rokiem_2020(strona):
    expect(strona.locator("#pop")).to_contain_text("Dlaczego nie ma 2020?")
    zamknij_powitanie(strona)
    strona.reload()
    expect(strona.locator("#main li").first).to_be_visible()
    expect(strona.locator("#pop")).to_be_hidden()


def test_wyszukiwarka_prowadzi_do_karty(strona):
    zamknij_powitanie(strona)
    strona.locator("#q").fill("hey jude")
    strona.locator("#res [data-pick]").first.click()
    expect(strona.locator("#song h2")).to_contain_text("Hey Jude")
    expect(strona.locator("#song .five")).to_contain_text("2025")


def test_1983_jest_czerwony_a_sasiedzi_nie(strona):
    zamknij_powitanie(strona)
    assert kolor(strona, ".band", "backgroundColor") == POMARANCZOWY
    strona.locator("#ed").select_option("1983")
    assert kolor(strona, ".band", "backgroundColor") == CZERWONY
    strona.locator('[data-ed="1"]').click()
    expect(strona.locator("#ed")).to_have_value("1994")
    assert kolor(strona, ".band", "backgroundColor") == ROZOWY
    strona.locator('[data-ed="-1"]').click()
    strona.locator('#gr [data-val="rankingi"]').click()
    assert kolor(strona, ".band", "backgroundColor") == ROZOWY


def test_kropka_1983_na_wykresie(strona):
    zamknij_powitanie(strona)
    strona.locator("#ed").select_option("1983")
    strona.locator("#main li .li").first.click()
    assert kolor(strona, '#song [data-dot="1983"]', "fill") == CZERWONY


def test_kolory_zmian_w_obu_motywach(strona):
    zamknij_powitanie(strona)
    for motyw in ("ciemny", "jasny"):
        barwy = {kolor(strona, f'.li[aria-pressed="false"] .{k}') for k in ("up", "dn", "eq")}
        assert len(barwy) == 3, motyw
        if motyw == "ciemny":
            strona.evaluate("scrollTo(0, 0)")
            strona.locator("#motyw").click()
    expect(strona.locator(".up").first).to_contain_text("▲")
    expect(strona.locator(".dn").first).to_contain_text("▼")


def test_wersja_angielska(strona):
    zamknij_powitanie(strona)
    strona.locator("#jezyk").click()
    expect(strona.locator("#gr")).to_contain_text("Rankings")
    strona.locator("#info").click()
    expect(strona.locator("#pop")).to_contain_text("Why is there no 2020?")


def test_strona_nie_przewija_sie_w_bok(strona):
    zamknij_powitanie(strona)
    for grupa in ("rankingi", "edycje"):
        strona.locator(f'#gr [data-val="{grupa}"]').click()
        for i in range(strona.locator("#vw button").count()):
            strona.locator("#vw button").nth(i).click()
            assert strona.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_przewodnik_przechodzi_wszystkie_kroki(strona):
    zamknij_powitanie(strona)
    strona.locator("#tur-go").click()
    ile = 14 if strona.telefon else 13
    for nr in range(1, ile + 1):
        expect(strona.locator("#tb span")).to_have_text(f"{nr} z {ile}")
        strona.locator("#tb-n").click()
    expect(strona.locator("#tb")).to_contain_text("To wszystko")
