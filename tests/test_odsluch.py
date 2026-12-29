"""Próba odsłuchu. Odtwarzacza Apple nie wczytujemy naprawdę, żeby testy nie zależały od sieci."""
from urllib.parse import parse_qs, urlsplit

import pytest
from playwright.sync_api import expect, sync_playwright

from src.db import connect
from src.odsluch import proba
from src.strona import buduj

APPLE = "https://embed.music.apple.com/"


@pytest.fixture(scope="module")
def strony(tmp_path_factory):
    conn = connect()
    try:
        utwory = buduj.pobierz(conn)
    finally:
        conn.close()
    szablon, folder = buduj.SZABLON.read_text(encoding="utf-8"), tmp_path_factory.mktemp("odsluch")
    pliki = proba.zbuduj(szablon, utwory) | {"zwykla.html": buduj.zloz(szablon, utwory)}
    for nazwa, tekst in pliki.items():
        (folder / nazwa).write_text(tekst, encoding="utf-8")
    return folder


@pytest.fixture(params=[(360, 740), (1280, 850)], ids=["telefon", "komputer"])
def otworz(request, strony):
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        w, h = request.param
        ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
        bledy = []

        def _otworz(nazwa, tytul):
            page = ctx.new_page()
            page.set_default_timeout(5000)
            page.telefon, page.apple = w < 500, []
            page.on("pageerror", lambda e: bledy.append(str(e)))
            ctx.route(APPLE + "**", lambda r: (page.apple.append(r.request.url), r.fulfill(body="ok")))
            ctx.route("https://www.youtube.com/**", lambda r: r.fulfill(body="ok"))
            page.goto((strony / nazwa).as_uri())
            page.locator("#pop-x").click()
            wybierz(page, tytul)
            return page
        yield _otworz
        b.close()
        assert bledy == []


def wybierz(page, tytul):
    page.locator("#q").fill(tytul)
    page.locator("#res [data-pick]").first.click()


def test_zwykla_strona_nie_ma_odsluchu(otworz):
    assert otworz("zwykla.html", "uptown girl").locator(".play").count() == 0


def test_youtube_otwiera_sie_obok(otworz):
    page = otworz("odsluch-youtube.html", "uptown girl")
    adres = page.url
    with page.context.expect_page() as nowa:
        page.locator("#song .play").click()
    assert parse_qs(urlsplit(nowa.value.url).query)["search_query"] == ["Billy Joel Uptown Girl"]
    assert page.url.split("#")[0] == adres.split("#")[0]
    expect(page.locator("#song h2")).to_contain_text("Uptown Girl")


def test_apple_laduje_sie_dopiero_po_kliknieciu(otworz):
    page = otworz("odsluch-apple.html", "uptown girl")
    assert page.apple == [] and page.locator("iframe").count() == 0
    page.locator("#song .play").click()
    expect(page.locator("#gra iframe")).to_be_visible()
    assert page.apple == [APPLE + "pl/album/uptown-girl/259814641?i=259814810"]
    page.locator("#song .play").click()
    assert page.locator("#gra").count() == 0


def test_zmiana_utworu_i_powrot_do_listy_wylaczaja_muzyke(otworz):
    page = otworz("odsluch-apple.html", "uptown girl")
    page.locator("#song .play").click()
    wybierz(page, "fireball")
    assert page.locator("#gra").count() == 0
    page.locator("#song .play").click()
    if page.telefon:
        page.locator("#back").click()
        assert page.locator("#gra").count() == 0


def test_bez_dopasowania_nie_ma_przycisku(otworz):
    assert otworz("odsluch-apple.html", "purple rain").locator(".play").count() == 0


def test_lista_wyboru_prowadzi_do_kazdego_utworu(otworz):
    page = otworz("odsluch-apple.html", "purple rain")
    for nr in page.locator("#proba option").evaluate_all("L => L.map(o => o.value).filter(Boolean)"):
        page.locator("#proba").select_option(nr)
        expect(page.locator("#song .play")).to_have_attribute("data-play", nr)


def test_zla_lista_nie_przechodzi():
    with pytest.raises(ValueError, match="Inny utwór"):
        proba.czytaj([[1, "Inny", "Ktoś", 2000, "", "", {}]])
