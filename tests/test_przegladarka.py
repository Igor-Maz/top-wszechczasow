"""Klikanie po stronie w prawdziwej przeglądarce (Edge z Windows), na telefonie i komputerze.

Dane pochodzą z właściwej bazy, tylko do odczytu.
"""
import json
import re
from datetime import datetime

import pytest
from playwright.sync_api import expect, sync_playwright

from src.db import connect
from src.strona import buduj

EKRANY = {"telefon": (360, 740), "komputer": (1280, 850)}
CZERWONY, ROZOWY, POMARANCZOWY = "rgb(255, 75, 75)", "rgb(255, 95, 174)", "rgb(255, 122, 26)"


NOWY = {"miejsce": "41", "wykonawca": "Zespół Testowy", "tytul": "Nowa Piosenka", "rok": ""}


@pytest.fixture(scope="module")
def adresy(tmp_path_factory):
    """Zwykła strona i strona w trakcie Topu: udajemy, że znamy miejsca 41-357, ułożone jak w 2024."""
    conn = connect()
    try:
        utwory = buduj.pobierz(conn)
    finally:
        conn.close()
    lista = [{"miejsce": str(u[6]["2024"]), "wykonawca": u[2], "tytul": u[1], "rok": str(u[3])}
             for u in utwory if u[6].get("2024", 0) > 41]
    zywo = buduj.na_zywo(utwory, [*lista, NOWY], datetime(2027, 1, 3, 14, 10))
    szablon, folder, wynik = buduj.SZABLON.read_text(encoding="utf-8"), tmp_path_factory.mktemp("strona"), {}
    for nazwa, z in (("zwykla", None), ("zywo", zywo)):
        plik = folder / f"{nazwa}.html"
        plik.write_text(buduj.zloz(szablon, utwory, z), encoding="utf-8")
        wynik[nazwa] = plik.as_uri()
    return wynik


@pytest.fixture(scope="module")
def przegladarka():
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        yield b
        b.close()


@pytest.fixture(params=EKRANY)
def strona(request, przegladarka, adresy):
    yield from otworz(request, przegladarka, adresy["zwykla"])


@pytest.fixture(params=EKRANY)
def na_zywo(request, przegladarka, adresy):
    yield from otworz(request, przegladarka, adresy["zywo"])


def otworz(request, przegladarka, adres):
    w, h = EKRANY[request.param]
    ctx = przegladarka.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
    ctx.route(re.compile("^https?://"), lambda r: r.abort())  # test nie zależy od internetu
    ctx.clock.set_fixed_time(datetime(2026, 12, 30, 12))  # zapowiedź 6. Topu zależy od daty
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


def test_podpisy_stacji_nad_ich_czescia_wykresu(strona):
    """Nazwa stoi na środku swoich lat i ma kolor swojej linii."""
    zamknij_powitanie(strona)
    strona.locator("#q").fill("brothers in arms")
    strona.locator("#res [data-pick]").first.click()
    podpisy = strona.locator('#song svg[data-id] text[y="13"]')
    assert podpisy.all_text_contents() == ["Trójka", "357"]
    for i, (od, do) in enumerate([(1983, 2019), (2021, 2025)]):
        srodek, kolory = strona.evaluate("""([i, od, do_]) => {
            const svg = document.querySelector('#song svg[data-id]'), t = svg.querySelectorAll('text[y="13"]')[i];
            // W 1983 utworu nie było, więc początek wyznacza podpis roku
            const k = r => +(r === 1983 ? svg.querySelector('text[y="283"]').getAttribute('x')
                                       : svg.querySelector(`[data-dot="${r}"]`).getAttribute('cx'));
            return [+t.getAttribute('x') - (k(od) + k(do_)) / 2,
                    [getComputedStyle(t).fill, getComputedStyle(svg.querySelector(`[data-dot="${do_}"]`)).fill]] }""", [i, od, do])
        assert abs(srodek) < 1 and kolory[0] == kolory[1]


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
# ---------- 6. Top na żywo ----------

def test_przed_topem_jest_zapowiedz_bez_edycji_2026(strona):
    zamknij_powitanie(strona)
    zapowiedz = strona.locator("#main .zapow")
    expect(zapowiedz).to_have_text("6. Top już 1 stycznia 2027")
    assert "swieci" in zapowiedz.get_attribute("class") and strona.locator("button.swieci").count() == 0
    assert strona.locator('#ed option', has_text="2026").count() == 0
    assert "Na żywo" not in strona.locator("body").inner_text()
    strona.locator("#ed").select_option("2024")
    assert strona.locator(".zapow").count() == 0


@pytest.mark.parametrize("kiedy, ile", [((2027, 1, 1, 23, 59), 1), ((2027, 1, 2, 0, 1), 0)])
def test_zapowiedz_znika_2_stycznia(strona, kiedy, ile):
    strona.clock.set_fixed_time(datetime(*kiedy))
    strona.reload()
    expect(strona.locator("#main li").first).to_be_visible()
    assert strona.locator(".zapow").count() == ile


def test_na_zywo_start_zostaje_na_2025_i_prowadzi_do_2026(na_zywo):
    zamknij_powitanie(na_zywo)
    expect(na_zywo.locator("#ed")).to_have_value("2025")
    expect(na_zywo.locator("button.swieci")).to_contain_text("już do miejsca 41")
    assert na_zywo.locator(".zapow").count() == 0
    na_zywo.locator('[data-rok="2026"]').click()
    expect(na_zywo.locator("#ed")).to_have_value("2026")
    expect(na_zywo.locator(".zy").first).to_contain_text("niedziela, 14:10")
    expect(na_zywo.locator(".zy").first).to_contain_text("317 z 357 miejsc, najwyższe to 41")
    assert na_zywo.locator("#main ol > li").count() == 317
    assert na_zywo.locator("#main .up").count() and na_zywo.locator("#main .dn").count()


def test_nieznany_utwor_ma_karte_bez_roku(na_zywo):
    zamknij_powitanie(na_zywo)
    na_zywo.locator("#q").fill("nowa piosenka")
    na_zywo.locator("#res [data-pick]").first.click()
    karta = na_zywo.locator("#song")
    expect(karta).to_contain_text("6. Top, na żywo: 41. miejsce")
    assert "null" not in karta.inner_text() and "undefined" not in karta.inner_text()


def test_jeszcze_nie_zabrzmialy(na_zywo):
    zamknij_powitanie(na_zywo)
    na_zywo.locator('#vw [data-val="czekamy"]').click()
    expect(na_zywo.locator("#main")).to_contain_text("Do końca zostało 40 miejsc")
    expect(na_zywo.locator("#main li").first).to_contain_text("Nothing Compares 2 U")
    assert na_zywo.evaluate("document.documentElement.scrollWidth <= innerWidth")
    na_zywo.locator('#st [data-val="t"]').click()
    expect(na_zywo.locator("#ed")).to_have_value("2019")


def test_to_samo_miejsce_w_trwajacym_topie(na_zywo):
    zamknij_powitanie(na_zywo)
    na_zywo.locator("#jump").fill("5")
    na_zywo.locator("#jump-all").click()
    expect(na_zywo.locator("#pop li").first).to_contain_text("jeszcze nie znamy")


def test_rankingi_nie_licza_trwajacego_topu(przegladarka, adresy):
    wyniki = []
    for adres in adresy.values():
        ctx = przegladarka.new_context(viewport={"width": 1280, "height": 850})
        ctx.route(re.compile("^https?://"), lambda r: r.abort())
        page = ctx.new_page()
        page.goto(adres)
        teksty = []
        for radio in ("radio357", "trojka", "lacznie"):
            for widok in ("ranking", "wykonawcy", "kraje", "albumy", "dekady"):
                page.evaluate("h => { location.hash = h }", f"{radio}-{widok}")
                page.wait_for_function("h => document.querySelector(`#vw [data-val=${h}]`)?.ariaPressed === 'true'", arg=widok)
                teksty.append(page.locator("#main").inner_text())
        ctx.close()
        wyniki.append(teksty)
    assert len(set(wyniki[0])) == 15
    assert wyniki[0] == wyniki[1]
def test_przycisk_w_2026_prowadzi_do_jeszcze_nie(na_zywo):
    zamknij_powitanie(na_zywo)
    na_zywo.locator("#ed").select_option("2026")
    na_zywo.locator("button.swieci").click()
    expect(na_zywo.locator('#vw [data-val="czekamy"]')).to_have_attribute("aria-pressed", "true")
    assert na_zywo.locator("button.swieci").count() == 0


def test_podpisy_lat(strona):
    sprawdz_podpisy_lat(strona, "25")


def test_podpisy_lat_na_zywo(na_zywo):
    sprawdz_podpisy_lat(na_zywo, "26")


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
    profil = strona.locator("#pop").get_by_role("link", name="LinkedIn, nowa karta")
    assert re.fullmatch(r"https://www\.linkedin\.com/in/[\w-]+/", profil.get_attribute("href"))
    assert profil.get_attribute("target") == "_blank"
    zamknij_powitanie(strona)
    strona.locator("#jezyk").click()
    strona.locator("footer [data-kto]").click()
    expect(strona.locator('footer a[href^="mailto:"]')).to_be_visible()
    expect(strona.locator('footer a[href*="linkedin.com/in/"]')).to_be_visible()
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


def podswietlony(page):
    return page.locator("#res .akt")


def test_strzalki_chodza_po_podpowiedziach(strona):
    zamknij_powitanie(strona)
    q = strona.locator("#q")
    q.fill("pink")
    wyniki = strona.locator("#res [data-pick]")
    expect(podswietlony(strona)).to_have_count(0)
    q.press("ArrowDown")
    q.press("ArrowDown")
    expect(podswietlony(strona)).to_have_count(1)
    expect(wyniki.nth(1)).to_have_class(re.compile("akt"))
    assert q.get_attribute("aria-activedescendant") == wyniki.nth(1).get_attribute("id")
    q.press("ArrowUp")
    expect(wyniki.nth(0)).to_have_class(re.compile("akt"))
    q.press("ArrowUp")  # z pierwszego wiersza na ostatni, czyli "Pokaż wszystkie"
    expect(strona.locator("#more-res")).to_have_class(re.compile("akt"))
    q.press("Enter")
    expect(wyniki.nth(6)).to_have_class(re.compile("akt"))
    pudlo, wiersz = strona.locator("#res").bounding_box(), wyniki.nth(6).bounding_box()
    assert pudlo["y"] <= wiersz["y"] and wiersz["y"] + wiersz["height"] <= pudlo["y"] + pudlo["height"] + 1
    tytul = wyniki.nth(6).locator("b").inner_text()
    q.press("Enter")
    expect(strona.locator("#song h2")).to_contain_text(tytul)
    expect(strona.locator("#res")).to_be_hidden()


def test_enter_bez_strzalek_otwiera_pierwszy_wynik(strona):
    zamknij_powitanie(strona)
    strona.locator("#q").fill("hey jude")
    strona.locator("#q").press("Enter")
    expect(strona.locator("#song h2")).to_contain_text("Hey Jude")


def test_mysz_i_strzalki_podswietlaja_jeden_wiersz(strona):
    zamknij_powitanie(strona)
    strona.locator("#q").fill("pink")
    wyniki = strona.locator("#res [data-pick]")
    wyniki.nth(2).hover()
    expect(wyniki.nth(2)).to_have_class(re.compile("akt"))
    strona.locator("#q").press("ArrowDown")
    expect(wyniki.nth(3)).to_have_class(re.compile("akt"))
    expect(podswietlony(strona)).to_have_count(1)


def sprawdz_srodek(page, numer, rok):
    """Lista stoi na podanym Topie, a utwór jest w środkowej części widocznego kawałka listy."""
    if page.telefon:
        page.locator("#back").click()
    expect(page.locator("#ed")).to_have_value(str(rok))
    expect(page.locator(f"#s{numer} > button")).to_have_attribute("aria-pressed", "true")
    gora, srodek, dol = page.evaluate(
        "id=>{const b=document.getElementById('s'+id).getBoundingClientRect();"
        "return[document.querySelector('nav').getBoundingClientRect().bottom,b.top+b.height/2,innerHeight]}", numer)
    assert abs(srodek - (gora + dol) / 2) < 40


def utwory(page):
    """Numer, tytuł z wykonawcą i miejsca {rok: miejsce} z danych zapisanych w stronie."""
    dane = json.loads(page.locator("#dane").text_content())
    return [(u[0], f"{u[1]} {u[2]}", {int(r): m for r, m in u[6].items()}) for u in dane]


def wyszukaj(page, numer, fraza):
    page.locator("#q").fill(fraza)
    page.locator(f"#res [data-pick='{numer}']").click()


def test_wyszukany_utwor_jest_na_srodku_listy(strona):
    zamknij_powitanie(strona)
    numer, fraza, m = next(u for u in utwory(strona) if u[1] == "High Hopes Pink Floyd")
    assert m[2025] == 47
    wyszukaj(strona, numer, fraza)
    sprawdz_srodek(strona, numer, 2025)


def test_utwor_spoza_ostatniego_topu_otwiera_swoj_ostatni_top(strona):
    zamknij_powitanie(strona)
    numer, fraza, m = next(u for u in utwory(strona) if max(u[2]) < 2019 and 30 < u[2][max(u[2])] < 80)
    wyszukaj(strona, numer, fraza)
    sprawdz_srodek(strona, numer, max(m))


def test_wyszukiwarka_drugi_raz_przy_otwartej_karcie(strona):
    zamknij_powitanie(strona)
    for fraza in ("again archive", "high hopes"):
        strona.locator("#q").fill(fraza)
        strona.locator("#q").press("Enter")
    sprawdz_srodek(strona, next(u[0] for u in utwory(strona) if u[1] == "High Hopes Pink Floyd"), 2025)


def ustaw(page, **wybor):
    for grupa, wartosc in wybor.items():
        page.locator(f"[data-set='{grupa}'][data-val='{wartosc}']").click()


def numer_utworu(page, fraza):
    return next(u[0] for u in utwory(page) if u[1] == fraza)


@pytest.mark.parametrize("wybor, fraza", [
    ({"st": "t", "g": "rankingi", "pl": "p"}, "Warszawa T.Love"),
    ({"st": "l", "sc": "o"}, "Hey Joe The Jimi Hendrix Experience"),
    ({"st": "l", "sc": "s"}, "Hey Joe The Jimi Hendrix Experience"),
    ({"st": "r", "g": "rankingi"}, None),  # utwór spoza pierwszej setki, trzeba dociągnąć listę
    ({"st": "l", "v": "wykonawcy"}, "High Hopes Pink Floyd"),
    ({"st": "l", "v": "kraje"}, "High Hopes Pink Floyd"),
    ({"st": "l", "v": "albumy"}, "Wish You Were Here Pink Floyd"),
])
def test_wyszukiwarka_zostaje_w_rankingu(strona, wybor, fraza):
    zamknij_powitanie(strona)
    ustaw(strona, **wybor)
    if fraza is None:  # ma tylko odległe miejsca, więc mało punktów
        fraza = next(u[1] for u in utwory(strona) if min(u[2]) == 2025 and u[2][2025] > 340)
    numer, tytul = numer_utworu(strona, fraza), strona.locator("#main h2").text_content()
    strona.locator("#q").fill(fraza)
    podpowiedz = strona.locator(f"#res [data-pick='{numer}']")
    expect(podpowiedz).to_contain_text("w rankingu")
    miejsce = podpowiedz.locator(".n").inner_text()
    podpowiedz.click()
    if strona.telefon:
        strona.locator("#back").click()
    assert strona.locator("#main h2").text_content() == tytul
    for grupa, wartosc in wybor.items():
        expect(strona.locator(f"[data-set='{grupa}'][data-val='{wartosc}']")).to_have_attribute("aria-pressed", "true")
    wiersz = strona.locator(f"#s{numer} > button")
    expect(wiersz).to_have_attribute("aria-pressed", "true")
    assert wiersz.locator(".n").inner_text() == miejsce
    w = wiersz.bounding_box()
    gora = strona.evaluate("document.querySelector('nav').getBoundingClientRect().bottom")
    wysokosc = strona.viewport_size["height"]
    na_koncu = strona.evaluate("scrollY+innerHeight>=document.documentElement.scrollHeight-2")
    assert w["y"] >= gora and w["y"] + w["height"] <= wysokosc
    assert na_koncu or abs(w["y"] + w["height"] / 2 - (gora + wysokosc) / 2) < 40


@pytest.mark.parametrize("wybor, opis", [({"st": "r", "g": "rankingi"}, "poza rankingiem"),
                                         ({"st": "l", "v": "dekady"}, "w Topie")])
def test_utwor_spoza_rankingu_otwiera_karte_i_nie_zmienia_widoku(strona, wybor, opis):
    zamknij_powitanie(strona)
    ustaw(strona, **wybor)
    tytul = strona.locator("#main h2").text_content()
    strona.locator("#q").fill("warszawa t.love")
    expect(strona.locator("#res [data-pick]").first).to_contain_text(opis)
    strona.locator("#q").press("Enter")
    expect(strona.locator("#song h2")).to_contain_text("Warszawa")
    assert strona.locator("#main h2").text_content() == tytul


def test_link_w_dekadach_nie_zmienia_widoku(strona):
    zamknij_powitanie(strona)
    ustaw(strona, st="l", v="dekady")
    tytul = strona.locator("#main h2").text_content()
    strona.locator("#main .lnk").first.click()
    assert strona.locator("#main h2").text_content() == tytul


def test_wyszukany_utwor_w_trakcie_topu_pokazuje_2026(na_zywo):
    zamknij_powitanie(na_zywo)
    # Trwający Top jest ułożony jak ten za 2024
    numer, fraza, _ = next(u for u in utwory(na_zywo) if 100 < u[2].get(2024, 0) < 300)
    wyszukaj(na_zywo, numer, fraza)
    sprawdz_srodek(na_zywo, numer, 2026)


def test_piosenka_bez_plyty_w_albumach_jest_poza_rankingiem(strona):
    zamknij_powitanie(strona)
    ustaw(strona, st="l", v="albumy")
    strona.locator("#q").fill("high hopes")  # jedyna piosenka z "The Division Bell" w Topach
    expect(strona.locator("#res [data-pick]").first).to_contain_text("poza rankingiem")


def test_wstecz_w_przegladarce_wraca_do_topu_z_utworem(strona):
    zamknij_powitanie(strona)
    ustaw(strona, g="rankingi")
    ustaw(strona, g="edycje")  # adres #radio357-edycje, a utwór jest tylko w Trójce
    numer, fraza, m = next(u for u in utwory(strona) if max(u[2]) < 2019 and 30 < u[2][max(u[2])] < 80)
    wyszukaj(strona, numer, fraza)
    expect(strona).to_have_url(re.compile(f"#utwor-{numer}$"))
    strona.go_back()
    expect(strona).to_have_url(re.compile("#trojka-edycje$"))
    expect(strona.locator("#ed")).to_have_value(str(max(m)))
    expect(strona.locator(f"#s{numer} > button")).to_be_in_viewport()


def test_utwor_spoza_rankingu_nie_rozwija_listy(strona):
    zamknij_powitanie(strona)
    ustaw(strona, st="r", g="rankingi")
    strona.locator("#q").fill("warszawa t.love")
    strona.locator("#q").press("Enter")
    expect(strona.locator("#main > ol > li")).to_have_count(100)
