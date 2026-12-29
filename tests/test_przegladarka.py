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


def test_podpisy_lat(strona):
    sprawdz_podpisy_lat(strona, "25")


def sprawdz_podpisy_lat(page, ostatni):
    """Zaczynają się od 83 i 94, kończą na ostatnim Topie i nie nachodzą na siebie."""
    zamknij_powitanie(page)
    page.locator("#q").fill("brothers in arms")
    page.locator("#res [data-pick]").first.click()
    lata = page.locator('#song svg[data-id] text[y="283"]').evaluate_all(
        "L => L.map(e => { const b = e.getBoundingClientRect(); return [e.textContent, b.left, b.right] })")
    assert [t for t, *_ in lata][:2] == ["83", "94"]
    assert lata[-1][0] == ostatni
    assert len(lata) >= 12
    assert all(b[1] - a[2] >= 4 for a, b in zip(lata, lata[1:]))


def test_dane_autora_dopiero_po_kliknieciu(strona):
    """Nazwiska i adresu nie ma w kodzie strony, pokazuje je przycisk, w obu językach."""
    assert "mazgaj" not in strona.content().lower() and "mailto:" not in strona.locator("#pop").inner_html()
    strona.locator("#pop [data-kto]").click()
    link = strona.locator('#pop a[href^="mailto:"]')
    expect(link).to_be_focused()
    assert re.fullmatch(r"[\w.]+@[\w.]+", link.inner_text())
    assert strona.locator("#pop [data-kto]").count() == 0
    zamknij_powitanie(strona)
    strona.locator("#jezyk").click()
    strona.locator("footer [data-kto]").click()
    expect(strona.locator('footer a[href^="mailto:"]')).to_be_visible()
def test_logo_miesci_sie_obok_przyciskow(strona):
    zamknij_powitanie(strona)
    for szer in ([320, 360, 430] if strona.telefon else [900, 1280]):
        strona.set_viewport_size({"width": szer, "height": 740})
        logo, obok = strona.locator("#home").bounding_box(), strona.locator(".ops" if strona.telefon else "#q").bounding_box()
        assert logo["x"] + logo["width"] + 8 <= obok["x"], szer
def test_pierwsze_wejscie_zacheca_do_przewodnika(strona):
    przycisk = strona.locator("#tur-i")
    assert "zacheta" in przycisk.get_attribute("class")
    expect(przycisk).to_be_focused()  # żeby ramka fokusu na „Zamknij" nie odciągała uwagi
    assert "rgb(198, 255, 26)" in kolor(strona, "#tur-i", "boxShadow")
    zamknij_powitanie(strona)
    strona.locator("#info").click()
    assert "zacheta" not in przycisk.get_attribute("class")
    przycisk.click()
    expect(strona.locator("#tur")).to_be_visible()


def test_posluchaj_otwiera_youtube_obok(strona):
    zamknij_powitanie(strona)
    strona.locator("#q").fill("hey jude")
    strona.locator("#res [data-pick]").first.click()
    link = strona.locator("#song .play")
    assert link.get_attribute("href") == "https://www.youtube.com/results?search_query=The%20Beatles%20Hey%20Jude"
    assert strona.locator("#song .play svg").bounding_box()["width"] == 20
    assert strona.locator("#song svg[data-id] [data-dot]").count() > 0
    with strona.context.expect_page():
        link.click()
    expect(strona.locator("#song h2")).to_contain_text("Hey Jude")
