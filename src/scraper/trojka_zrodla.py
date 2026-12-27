"""Odczyt Trójkowego Topu Wszech Czasów ze źródeł zapisanych w data/raw/trojka.

1983-2017: archiwum audycji Marka Niedźwieckiego (lpmn.pl, kopia z Internet Archive).
2018-2019: artykuły z wynikami na stronie Trójki.
Bierzemy tylko miejsca 1-100, bo dalszych nie ma dla wszystkich lat.
"""
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from src.scraper.nazwy import klucz

RAW_DIR = Path("data/raw/trojka")
_IA = "https://web.archive.org/web/"
ZRODLA = {
    "lpmn_2017": _IA + "20200220221442id_/http://www.lpmn.pl/twc_pr3.php",
    "lpmn_2009": _IA + "20200102023108id_/http://www.lpmn.pl/twc_pr3.php?t=16",
    "lpmn_1983": _IA + "20200101201431id_/http://www.lpmn.pl/twc_pr3.php?t=0",
    "trojka_2018": "https://trojka.polskieradio.pl/artykul/2239601",
    "trojka_2019": "https://trojka.polskieradio.pl/artykul/2429313",
}
MAX_MIEJSCE = 100


class BledneDane(Exception):
    """Źródło nie wygląda tak, jak oczekujemy."""


def pobierz_brakujace():
    """Pobiera tylko pliki, których jeszcze nie ma. Archiwalne wyniki się nie zmieniają."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for nazwa, url in ZRODLA.items():
        plik = RAW_DIR / f"{nazwa}.html"
        if not plik.exists():
            resp = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
            plik.write_bytes(resp.content)


def _tekst(el) -> str:
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip() if el else ""


def _rok_z_naglowka(naglowek: str) -> int:
    n = int(naglowek[1:])
    return n + (1900 if n > 50 else 2000)


def czytaj_lpmn(html: bytes) -> dict[int, dict]:
    """Zwraca {id LPMN: {wykonawca, tytul, rok, album, miejsca: {rok edycji: miejsce}}}."""
    soup = BeautifulSoup(html, "html.parser")
    tabela = max(soup.find_all("table"), key=lambda t: len(t.find_all("tr")), default=None)
    if tabela is None:
        raise BledneDane("Brak tabeli z wynikami")
    wiersze = tabela.find_all("tr")
    naglowki = [_tekst(c) for c in wiersze[0].find_all(["td", "th"])]

    utwory = {}
    for tr in wiersze[1:]:
        m = re.search(r"id=(\d+)", tr.get("onclick", ""))
        if not m:
            continue
        komorki = tr.find_all("td")
        if len(komorki) < 5:  # kopia strony 2009 urywa się na ostatnim wierszu (miejsce 1148)
            if int(_tekst(komorki[0])) <= MAX_MIEJSCE:
                raise BledneDane(f"Ucięty wiersz w top {MAX_MIEJSCE}")
            continue
        opis = komorki[4]
        nazwa = opis.find("div", class_=None)
        czesci = [re.sub(r"\s+", " ", x).strip() for x in nazwa.get_text("\n").split("\n")]
        czesci = [x for x in czesci if x]
        if len(czesci) == 1:  # nowszy układ: WYKONAWCA — Tytuł w jednej linii
            czesci = re.split(r"\s+—\s+", czesci[0], maxsplit=1)
        if len(czesci) < 2:
            raise BledneDane(f"Nie umiem odczytać utworu: {czesci}")
        rok = re.search(r"\d{4}", _tekst(opis.find("div", class_="rok")))
        miejsca = {}
        # Przy remisie pierwsza kolumna bywa pusta, a miejsce jest w linku wiersza.
        w_linku = re.search(r"place=(\d+)", tr["onclick"])
        if w_linku:
            miejsca[_rok_z_naglowka(naglowki[0])] = int(w_linku.group(1))
        for naglowek, komorka in zip(naglowki, komorki):
            if re.fullmatch(r"'\d\d", naglowek) and _tekst(komorka).isdigit():
                rok_ed, miejsce = _rok_z_naglowka(naglowek), int(_tekst(komorka))
                if miejsca.setdefault(rok_ed, miejsce) != miejsce:
                    raise BledneDane(f"Sprzeczne miejsca w wierszu: {czesci} {rok_ed}")
        utwory[int(m.group(1))] = {
            "wykonawca": czesci[0],
            "tytul": " ".join(czesci[1:]),
            "rok": int(rok.group()) if rok else None,
            "album": _tekst(opis.find("div", class_="plyta")) or None,
            "miejsca": miejsca,
        }
    return utwory


def czytaj_artykul(html: bytes) -> dict[int, str]:
    """Zwraca {miejsce: 'Wykonawca TYTUŁ'} z artykułu Trójki."""
    soup = BeautifulSoup(html, "html.parser")
    for br in soup.find_all("br"):
        br.replace_with("\n")
    for p in soup.find_all(["p", "h1", "h2", "h3", "li", "div"]):
        p.append("\n")
    wynik = {}
    for linia in soup.get_text().split("\n"):
        linia = re.sub(r"\s+", " ", linia).strip()
        m = re.fullmatch(r"(\d{1,3})\. ?(.+)", linia)
        # Lista zaczyna się od 1 i idzie po kolei. To odcina tytuły typu „26. Top...".
        if m and int(m.group(1)) == len(wynik) + 1:
            wynik[int(m.group(1))] = m.group(2)
    return wynik


def wczytaj() -> dict[int, dict]:
    """Łączy wszystkie źródła i zostawia utwory, które choć raz były w top 100."""
    def html(nazwa):
        return (RAW_DIR / f"{nazwa}.html").read_bytes()

    utwory: dict[int, dict] = {}
    for nazwa in ("lpmn_1983", "lpmn_2009", "lpmn_2017"):
        for id_, u in czytaj_lpmn(html(nazwa)).items():
            if id_ not in utwory:
                utwory[id_] = u
                continue
            for rok, miejsce in u["miejsca"].items():
                if utwory[id_]["miejsca"].setdefault(rok, miejsce) != miejsce:
                    raise BledneDane(f"Sprzeczne miejsca: {u['wykonawca']} {u['tytul']} {rok}")

    for id_, u in DODATKOWE.items():
        utwory[id_] = {**u, "miejsca": {}}

    po_nazwie: dict[str, list[int]] = {}
    for id_, u in utwory.items():
        po_nazwie.setdefault(klucz(u["wykonawca"]) + klucz(u["tytul"]), []).append(id_)
    nieznane = []
    for rok in (2018, 2019):
        for miejsce, opis in czytaj_artykul(html(f"trojka_{rok}")).items():
            id_ = ARTYKUL_NA_LPMN.get(opis)
            if id_ is None:
                pasujace = po_nazwie.get(klucz(opis), [])
                if len(pasujace) != 1:
                    nieznane.append((rok, miejsce, opis, pasujace))
                    continue
                id_ = pasujace[0]
            if utwory[id_]["miejsca"].setdefault(rok, miejsce) != miejsce:
                raise BledneDane(f"{rok}: utwór {opis} występuje dwa razy")
    if nieznane:
        raise BledneDane(f"Nie rozpoznano wpisów z artykułów: {nieznane}")

    for u in utwory.values():
        u["miejsca"] = {r: m for r, m in u["miejsca"].items() if m <= MAX_MIEJSCE}
    return {id_: u for id_, u in utwory.items() if u["miejsca"]}


# Wpisy z artykułów zapisane inaczej niż w archiwum LPMN: {tekst z artykułu: id LPMN}
ARTYKUL_NA_LPMN: dict[str, int] = {
    "John Lennon IMAGINE": 919,
    "Prince PURPLE RAIN": 1521,
    "Pink Floyd ANOTHER BRICK IN THE WALL PART II": 1484,
    "Simon And Garfunkel THE SOUND OF SILENCE": 1720,
    "Simon & Garfunkel THE SOUND OF SILENCE": 1720,
    "Peter Gabriel & Kate Bush DON'T GIVE UP": 1470,
    "Nirvana COMES AS YOU ARE": 1367,
    "Bob Marley NO WOMAN, NO CRY": 210,
    "Luis Armstrong WHAT A WONDERFUL WORLD": 1121,
    "Jimi Hendrix ALL ALONG THE WATCHTOWER": 2030,
    "Mike Oldfield TUBULAR BELLS": 1276,
    "Perfect CHCIAŁBYM BYĆ SOBĄ": 1446,
    "The Doors HELLO, I LOVE YOU": 2009,
    "Genesis CARPET CRAWLERS": 705,
}

# Utwór z artykułu, którego nie ma w archiwum LPMN. Ujemne ID, żeby nie kolidowało z LPMN.
DODATKOWE: dict[int, dict] = {
    -1: {"wykonawca": "MARILLION", "tytul": "Fugazi", "rok": 1984, "album": "Fugazi"},
}
