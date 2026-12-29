from datetime import datetime

import psycopg2
import pytest

from src.strona import buduj, publikuj
from src.top6 import lista, sprawdz, zatwierdz

U = lista.Utwor
KATALOG = lista.Katalog([
    U(1, "Purple Rain", "Prince", 1984), U(2, "Don't Give Up", "Peter Gabriel & Kate Bush", 1986),
    U(3, "Layla", "Derek And The Dominos", 1970), U(4, "Again", "Archive", 2002),
    U(5, "Love Goes On!", "The Go-Betweens", 1988), U(6, "Changes", "Black Sabbath", 1972)])
FORUM = """objaśnienia: 1h - lp ● T5 ● T4 ● Wykonawca - TYTUŁ ●
9:00 - 10:00 Marcin Cichoński
1h
\t●\t309\t●\t255\t●\tx\t●\tArchive - AGAIN\t●\t-54 ●\t2525? głosów
1967 ● 1868 ● x ● Prince - PURPLE RAIN ● -99
● 180 ● 497 ● Black Sabbath - CHANGES ● 317
"""


def test_watek_forum():
    assert lista.czytaj_tekst(FORUM) == [(309, "Archive - AGAIN"), (180, "Black Sabbath - CHANGES")]


def test_wklejona_lista():
    tekst = "214. Prince - Purple Rain\n213) Archive – Again\n12:00 - 13:00 Ola Budka\n#212 U2 - One\nbrawo!\n358. A - B"
    assert lista.czytaj_tekst(tekst) == [(214, "Prince - Purple Rain"), (213, "Archive – Again"), (212, "U2 - One")]


@pytest.mark.parametrize("opis, status, tytul", [
    ("Archive - AGAIN", lista.PEWNE, "Again"),
    ("The Go - Betweens - LOVE GOES ON!", lista.PEWNE, "Love Goes On!"),
    ("Kate Bush & Peter Gabriel - DON'T GIVE UP", lista.SPRAWDZ, "Don't Give Up"),
    ("Prince And The Revolution - PURPLE RAIN", lista.SPRAWDZ, "Purple Rain"),
    ("Nowy Zespół - NOWY UTWÓR", lista.NOWOSC, "Nowy utwór"),
])
def test_dopasowanie(opis, status, tytul):
    w = lista.proponuj(10, opis, KATALOG)
    assert (w["status"], w["tytul"]) == (status, tytul)


def test_tabela_skokow_nie_udaje_miejsc():
    """Błąd z próby 28.12: „317 ● 180 ● … CHANGES" to skok o 317, a nie miejsce 317."""
    nowe = lista.nowe_propozycje([(180, "Black Sabbath - CHANGES"), (317, "Black Sabbath - CHANGES"),
                                  (180, "Archive - AGAIN")], KATALOG, [], [])
    assert [w["status"] for w in nowe] == [lista.PEWNE, lista.PODEJRZANE, lista.PODEJRZANE]


def test_czyjes_typy_nie_sa_pewne_i_nie_blokuja_prawdziwych(monkeypatch, tmp_path):
    monkeypatch.setattr(sprawdz, "pobierz_watek", lambda url: "Mój głos:\n1. Archive - Again\n" + FORUM)
    znalezione, obce = sprawdz.z_forum("x")
    sprawdz.dopisz(znalezione, KATALOG, tmp_path, obce)
    wynik = {w["miejsce"]: w["status"] for w in lista.czytaj_csv(tmp_path / "do_akceptacji.csv")}
    assert wynik == {"1": lista.PODEJRZANE, "309": lista.PEWNE, "180": lista.PEWNE}


def test_powtorka_i_poprawiona_pisownia_nie_wracaja(tmp_path):
    znalezione = [(309, "Archive - AGAIN"), (8, "Nowy Zespół - NOWY UTWÓR")]
    assert sprawdz.dopisz(znalezione, KATALOG, tmp_path) == 2
    assert sprawdz.dopisz(znalezione, KATALOG, tmp_path) == 0
    wiersze = lista.czytaj_csv(tmp_path / "do_akceptacji.csv")
    wiersze[1] |= {"tytul": "Nowy Utwór (poprawiony)", "ok": "t"}
    lista.zapisz_csv(tmp_path / "zatwierdzone.csv", lista.polacz([], wiersze), lista.KOL_ZATWIERDZONE)
    lista.zapisz_csv(tmp_path / "historia.csv", wiersze, lista.KOL_HISTORIA)
    lista.zapisz_csv(tmp_path / "do_akceptacji.csv", [], lista.KOL_PROPOZYCJE)
    assert sprawdz.dopisz(znalezione, KATALOG, tmp_path) == 0


def wiersz(miejsce, w="Archive", t="Again", ok="", status=lista.PEWNE, rok="2002"):
    return {"ok": ok, "miejsce": str(miejsce), "wykonawca": w, "tytul": t, "rok": rok,
            "status": status, "uwaga": "", "ze_zrodla": f"{w} - {t}"}


def test_niepewne_czekaja_na_decyzje():
    p = [wiersz(1), wiersz(2, ok="n"), wiersz(3, status=lista.SPRAWDZ), wiersz(4, status=lista.NOWOSC, ok="T")]
    tak, czeka = lista.do_publikacji(p)
    assert [w["miejsce"] for w in tak] == ["1", "4"]
    assert [w["miejsce"] for w in czeka] == ["3"]


@pytest.mark.parametrize("zle", [
    [wiersz(0)], [wiersz(358)], [wiersz("x")], [wiersz(5, w=" ")], [wiersz(5, rok="1066")],
    [wiersz(5), wiersz(5, t="Inny")], [wiersz(5), wiersz(6)]])
def test_bledna_lista_nie_przechodzi(zle):
    with pytest.raises(lista.BladListy):
        lista.polacz([], zle)
    with pytest.raises(lista.BladListy):  # ręczna poprawka w zatwierdzone.csv
        lista.polacz(zle, [])


def test_literowka_w_kolumnie_ok():
    with pytest.raises(lista.BladListy, match="„y”"):
        lista.do_publikacji([wiersz(5, ok="y")])


def test_autor_widzi_co_znika_i_co_sie_przesuwa():
    stara = [wiersz(11, t="Y"), wiersz(10, t="X")]
    assert lista.roznice(stara, lista.polacz(stara, [wiersz(11, t="X")])) == [
        "Znika ze strony: 11. Archive - Y", "Zmienia miejsce z 10 na 11: Archive - X"]


def test_poprawka_przesuwa_utwor():
    assert [w["miejsce"] for w in lista.polacz([wiersz(214)], [wiersz(215)])] == [215]


def test_luki():
    assert lista.luki([wiersz(10), wiersz(13)]) == [11, 12]


def test_csv_z_excela_w_cp1250(tmp_path):
    plik = tmp_path / "a.csv"
    plik.write_bytes("miejsce;tytul\r\n5;Zażółć\r\n;\r\n".encode("cp1250"))
    assert lista.czytaj_csv(plik) == [{"miejsce": "5", "tytul": "Zażółć"}]


def test_strona_bez_danych_na_zywo():
    utwory = [[4, "Again", "Archive", 2002, "", "", {"2025": 7}]]
    stan = datetime(2027, 1, 1, 14, 10)
    assert buduj.na_zywo(utwory, [], stan) is None
    zywo = buduj.na_zywo(utwory, [wiersz(9), wiersz(8, "Nowy", "Utwór", rok="")], stan)
    assert zywo == {"rok": 2026, "stan": "2027-01-01T14:10",
                    "m": [[4, 9, "Again", "Archive", 2002], [0, 8, "Utwór", "Nowy", None]]}
    utwory[0][6]["2026"] = 9  # po imporcie edycji do bazy tryb na żywo sam znika
    assert buduj.na_zywo(utwory, [wiersz(9)], stan) is None


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(lista, "FOLDER", tmp_path)
    monkeypatch.setattr("sys.argv", ["zatwierdz"])
    slad = []
    monkeypatch.setattr(buduj, "main", lambda: slad.append("buduj"))
    monkeypatch.setattr(publikuj, "publikuj", lambda: slad.append("publikuj"))
    lista.zapisz_csv(tmp_path / "do_akceptacji.csv", [wiersz(9)], lista.KOL_PROPOZYCJE)
    return tmp_path, slad


@pytest.mark.parametrize("odpowiedz, oczekiwane", [("n", []), ("", []), ("t", ["buduj", "publikuj"])])
def test_nic_bez_zgody_autora(folder, monkeypatch, odpowiedz, oczekiwane):
    sciezka, slad = folder
    monkeypatch.setattr("builtins.input", lambda _: odpowiedz)
    zatwierdz.main()
    assert slad == oczekiwane
    assert (sciezka / "zatwierdzone.csv").exists() == bool(oczekiwane)


def test_wiersz_dopisany_w_trakcie_pytania_zostaje(folder, monkeypatch):
    sciezka, _ = folder

    def odpowiedz(_):
        lista.zapisz_csv(sciezka / "do_akceptacji.csv", [wiersz(9), wiersz(8, t="Nowy")], lista.KOL_PROPOZYCJE)
        return "t"
    monkeypatch.setattr("builtins.input", odpowiedz)
    zatwierdz.main()
    assert [w["miejsce"] for w in lista.czytaj_csv(sciezka / "do_akceptacji.csv")] == ["8"]


def test_awaria_bazy_nie_publikuje(folder, monkeypatch):
    _, slad = folder

    def padla():
        raise psycopg2.OperationalError("brak połączenia")
    monkeypatch.setattr(buduj, "main", padla)
    monkeypatch.setattr("builtins.input", lambda _: "t")
    with pytest.raises(SystemExit, match="NIE OPUBLIKOWANO"):
        zatwierdz.main()
    assert slad == []


def test_kontrola_przed_wysylka(tmp_path, monkeypatch):
    monkeypatch.setattr(lista, "FOLDER", tmp_path / "top6")
    lata = {str(r): 1 for r in publikuj.LATA}
    utwory = [[i, "t", "a", 1990, "", "", lata] for i in range(600)]
    szablon, plik = buduj.SZABLON.read_text(encoding="utf-8"), tmp_path / "index.html"

    apple = {str(i): "x" for i in range(600)}

    def zapisz(miejsca, html=szablon, apple=apple):
        z = {"rok": 2026, "stan": "2027-01-01T10:00", "m": [[0, m, "t", "a", None] for m in miejsca]}
        plik.write_text(buduj.zloz(html, utwory, z if miejsca else None, {"apple": apple}), encoding="utf-8")
    zapisz([])
    assert publikuj.sprawdz_plik(plik) == 600
    for zle in ([5, 5], [3577]):
        zapisz(zle)
        with pytest.raises(publikuj.ZlaStrona):
            publikuj.sprawdz_plik(plik)
    zapisz([], szablon.replace("function show(", "function inna("))
    with pytest.raises(publikuj.ZlaStrona):
        publikuj.sprawdz_plik(plik)
    zapisz([], apple={})
    with pytest.raises(publikuj.ZlaStrona, match="Apple"):
        publikuj.sprawdz_plik(plik)
    zapisz([], szablon.replace("function show(", "function show(("))
    with pytest.raises(publikuj.ZlaStrona, match="składni|niekompletna"):
        publikuj.sprawdz_plik(plik)
    zapisz([], szablon.replace("function znajdz(id){", "function znajdz(id{"))
    with pytest.raises(publikuj.ZlaStrona, match="składni"):
        publikuj.sprawdz_plik(plik)
    # Wersja do artefaktu nie wychodzi na stronę
    plik.write_text(buduj.zloz(szablon, utwory), encoding="utf-8")
    with pytest.raises(publikuj.ZlaStrona, match="artefaktu"):
        publikuj.sprawdz_plik(plik)
    # Zatwierdzona lista jest, a strona powstała przed nią
    zapisz([])
    lista.zapisz_csv(tmp_path / "top6/zatwierdzone.csv", [wiersz(9)], lista.KOL_ZATWIERDZONE)
    with pytest.raises(publikuj.ZlaStrona, match="starsza"):
        publikuj.sprawdz_plik(plik)


def test_wrangler_nie_dostaje_hasla(tmp_path, monkeypatch):
    plik, wywolanie = tmp_path / "index.html", {}
    plik.write_text("x")
    monkeypatch.setenv("DB_PASSWORD", "testowe")
    monkeypatch.setattr(publikuj.shutil, "which", lambda _: "npx")
    monkeypatch.setattr(publikuj.subprocess, "run", lambda *a, **k: wywolanie.update(k))
    publikuj.na_cloudflare(plik, "projekt")
    assert not [k for k in wywolanie["env"] if k.startswith("DB_")]


def test_tylko_link_do_forum():
    with pytest.raises(ValueError):
        sprawdz.pobierz_watek("https://example.com/viewtopic.php?t=1")


@pytest.mark.parametrize("tresc", ["", "<html></html>",
    '<script type="application/json" id="dane">[[1,"a","b",1,"","",{"2025":1}]]</script></html>'])
def test_zepsuta_strona_nie_wychodzi(tmp_path, tresc):
    plik = tmp_path / "index.html"
    plik.write_text(tresc, encoding="utf-8")
    with pytest.raises(publikuj.ZlaStrona):
        publikuj.sprawdz_plik(plik)
def test_proba_nie_rusza_prawdziwej_listy_ani_strony(folder, monkeypatch, tmp_path):
    proba = tmp_path / "proba"
    lista.zapisz_csv(proba / "do_akceptacji.csv", [wiersz(300)], lista.KOL_PROPOZYCJE)
    przed = {p.name: p.read_bytes() for p in tmp_path.glob("*.csv")}
    monkeypatch.setattr(zatwierdz, "PROBA", proba)
    monkeypatch.setattr(buduj, "WYNIK", tmp_path / "index.html")
    monkeypatch.setattr("sys.argv", ["zatwierdz", "--proba"])
    monkeypatch.setattr("builtins.input", lambda _: "t")
    zatwierdz.main()
    assert {p.name: p.read_bytes() for p in tmp_path.glob("*.csv")} == przed
    assert [w["miejsce"] for w in lista.czytaj_csv(proba / "zatwierdzone.csv")] == ["300"]
    assert folder[1] == ["buduj"] and buduj.WYNIK.name == "proba.html"
