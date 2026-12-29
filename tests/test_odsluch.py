"""▶ w dwóch wersjach strony. Odtwarzacza Apple nie wczytujemy naprawdę, żeby testy nie zależały od sieci."""
import re

import pytest
from playwright.sync_api import expect, sync_playwright

from src.db import connect
from src.odsluch import dopasuj
from src.strona import buduj

APPLE = "https://embed.music.apple.com/"
LISTA = """song_id;wykonawca;tytul;adres
469;Billy Joel;Uptown Girl;pl/album/uptown-girl/259814641?i=259814810
1454;Deep Purple;Fireball;pl/album/fireball/1106194937?i=1106195318
"""


@pytest.fixture(scope="module")
def utwory():
    conn = connect()
    try:
        return buduj.pobierz(conn)
    finally:
        conn.close()


@pytest.fixture(scope="module")
def strony(tmp_path_factory, utwory):
    folder = tmp_path_factory.mktemp("odsluch")
    (folder / "apple.csv").write_text(LISTA, encoding="utf-8")
    with pytest.MonkeyPatch.context() as m:
        m.setattr(buduj, "APPLE", folder / "apple.csv")
        strona, artefakt = buduj.wersje(buduj.SZABLON.read_text(encoding="utf-8"), utwory)
    (folder / "strona.html").write_text(strona, encoding="utf-8")
    (folder / "artefakt.html").write_text(artefakt, encoding="utf-8")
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
            page.goto((strony / nazwa).as_uri())
            assert "zacheta" in page.locator("#tur-i").get_attribute("class")  # powitanie w obu wersjach
            page.locator("#pop-x").click()
            wybierz(page, tytul)
            return page
        yield _otworz
        b.close()
        assert bledy == []


def wybierz(page, tytul):
    page.locator("#q").fill(tytul)
    page.locator("#res [data-pick]").first.click()


def test_wersje_roznia_sie_tylko_odsluchem_i_tytulem(strony):
    def wspolne(nazwa):
        html = (strony / nazwa).read_text(encoding="utf-8")
        html = re.sub(r'(id="odsluch">).*?(</script>)', r"\1\2", html)
        return html.replace(buduj.TYTUL_ARTEFAKTU, buduj.TYTUL)
    assert wspolne("strona.html") == wspolne("artefakt.html")


def test_artefakt_ma_tylko_youtube(otworz):
    page = otworz("artefakt.html", "uptown girl")
    assert page.locator("[data-play]").count() == 0 and page.locator("a.play").count() == 1


def test_apple_laduje_sie_dopiero_po_kliknieciu(otworz):
    page = otworz("strona.html", "uptown girl")
    assert page.apple == [] and page.locator("iframe").count() == 0
    page.locator("#song .play").click()
    expect(page.locator("#gra iframe")).to_be_visible()
    assert page.apple == [APPLE + "pl/album/uptown-girl/259814641?i=259814810"]
    page.locator("#song .play").click()
    assert page.locator("#gra").count() == 0


def test_zmiana_utworu_i_powrot_do_listy_wylaczaja_muzyke(otworz):
    page = otworz("strona.html", "uptown girl")
    page.locator("#song .play").click()
    wybierz(page, "fireball")
    assert page.locator("#gra").count() == 0
    page.locator("#song .play").click()
    if page.telefon:
        page.locator("#back").click()
        assert page.locator("#gra").count() == 0


def test_bez_dopasowania_zostaje_youtube(otworz):
    page = otworz("strona.html", "purple rain")
    assert page.locator("[data-play]").count() == 0 and page.locator("a.play").count() == 1


def test_zla_lista_nie_przechodzi(tmp_path, monkeypatch):
    plik = tmp_path / "apple.csv"
    monkeypatch.setattr(buduj, "APPLE", plik)
    plik.write_text(LISTA, encoding="utf-8")
    with pytest.raises(ValueError, match="Inny utwór"):
        buduj.odtwarzacze([[469, "Inny", "Ktoś", 2000, "", "", {}]])
    plik.write_text(LISTA.replace("pl/album/uptown", "http://obcy/uptown"), encoding="utf-8")
    with pytest.raises(ValueError, match="Zły adres"):
        buduj.odtwarzacze([[469, "Uptown Girl", "Billy Joel", 1983, "", "", {}]])


def test_prawdziwa_lista_pasuje_do_bazy(utwory):
    assert len(buduj.odtwarzacze(utwory)["apple"]) > 0.9 * len(utwory)


def nagranie(tytul, plyta, wykonawca="U2", rok=1983):
    return {"trackName": tytul, "collectionName": plyta, "artistName": wykonawca, "previewUrl": "x",
            "trackViewUrl": "https://music.apple.com/pl/album/a/1?i=2", "releaseDate": f"{rok}-01-01"}


def test_dopasowanie_woli_wersje_studyjna():
    u = [1, "Sunday Bloody Sunday", "U2", 1983, "War"]
    studio = nagranie("Sunday Bloody Sunday", "War")
    inne = [nagranie("Sunday Bloody Sunday (Live)", "Under a Blood Red Sky (Live)"),
            nagranie("Sunday Bloody Sunday (Songs of Surrender)", "Songs of Surrender", rok=2023),
            nagranie("Sunday Bloody Sunday", "Karaoke Hits", "Karaoke U2"),
            nagranie("New Year's Day", "War")]
    assert dopasuj.wybierz(u, [*inne, studio])[1] is studio
    uwaga = dopasuj.uwaga(dopasuj.wybierz(u, inne)[0])
    assert "koncert" in uwaga or "inna wersja" in uwaga
    assert dopasuj.wybierz(u, inne[2:]) is None
    obcy = studio | {"trackViewUrl": studio["trackViewUrl"].replace("/pl/", "/us/")}
    assert dopasuj.wybierz(u, [obcy]) is None


def test_koncertowy_utwor_nie_jest_bledem():
    u = [1, "51", "TSA", 1982, "Live"]
    assert dopasuj.uwaga(dopasuj.wybierz(u, [nagranie("51 (Live)", "Live (Live)", "TSA", 1982)])[0]) == ""


def test_oryginal_z_innym_zapisem_wykonawcy_wygrywa():
    u = [16, "Purple Rain", "Prince", 1984, "Purple Rain"]
    oryginal = nagranie("Purple Rain", "Purple Rain", "Prince & The Revolution", 1984)
    pianino = nagranie("Purple Rain (Piano & a Microphone 1983 Version)", "Piano & a Microphone 1983", "Prince", 2018)
    ocena, r = dopasuj.wybierz(u, [pianino, oryginal])
    assert r is oryginal and dopasuj.uwaga(ocena) == ""
