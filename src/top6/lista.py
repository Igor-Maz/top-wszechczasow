"""Lista miejsc 6. Topu w trakcie emisji: odczyt tekstu, dopasowanie do bazy, pliki CSV.

Nic tu nie zapisuje do bazy. Pliki leżą w data/top6/:
    do_akceptacji.csv   propozycje; autor sprawdza je w Excelu
    zatwierdzone.csv    to, co widać na stronie
    historia.csv        wpisy już przyjęte, żeby nie wracały po poprawce pisowni
"""
import csv
import difflib
import re
from dataclasses import dataclass
from pathlib import Path

from src.scraper.nazwy import klucz, klucz_utworu

FOLDER = Path("data/top6")
ROK = 2026
LICZBA_MIEJSC = 357
PEWNE, SPRAWDZ, NOWOSC, ZMIANA, PODEJRZANE = "pewne", "SPRAWDŹ", "NOWOŚĆ?", "ZMIANA", "PODEJRZANE"
TAK, NIE = ("t", "tak"), ("n", "nie")
KOL_PROPOZYCJE = ["ok", "miejsce", "wykonawca", "tytul", "rok", "status", "uwaga", "ze_zrodla"]
KOL_ZATWIERDZONE = ["miejsce", "wykonawca", "tytul", "rok"]
KOL_HISTORIA = ["miejsce", "ze_zrodla"]


@dataclass(frozen=True)
class Utwor:
    id: int
    tytul: str
    wykonawca: str
    rok: int | None


# ---------- odczyt tekstu ----------

def czytaj_tekst(tekst: str) -> list[tuple[int, str]]:
    """Zwraca [(miejsce, "Wykonawca - Tytuł")] z wątku forum albo z wklejonej listy.

    Forum: „● 309 ● 255 ● x ● Stevie Wonder - TYTUŁ ● -54". Pierwsza liczba to tegoroczne miejsce.
    Lista: „309. Stevie Wonder - Tytuł". Pozostałe wiersze i miejsca spoza 1-357 pomijamy.
    """
    wynik = []
    for wiersz in tekst.splitlines():
        if "●" in wiersz:
            pola = [p.strip() for p in wiersz.split("●")]
            nr = next((p for p in pola if p), "")
            opis = next((p for p in pola if re.search(r"\S\s+[-–—]\s+\S", p)), "")
        else:
            m = re.match(r"\W*(\d{1,4})\s*(?:[.):]|[-–—]|\s)\s*(\S.*?\s[-–—]\s.*\S)\s*$", wiersz)
            # „12:00 - 13:00 Prowadzący" to godziny audycji, nie miejsce
            if not m or re.match(r"\W*\d{1,2}:\d\d", wiersz):
                continue
            nr, opis = m.groups()
        if nr.isdigit() and opis and 1 <= int(nr) <= LICZBA_MIEJSC:
            wynik.append((int(nr), re.sub(r"\s+", " ", opis)))
    return wynik


def _podzialy(opis: str) -> list[tuple[str, str]]:
    """Każdy możliwy podział na wykonawcę i tytuł, bo myślnik bywa też w nazwie."""
    return [(opis[:m.start()].strip(), opis[m.end():].strip())
            for m in re.finditer(r"\s+[-–—]\s+", opis)]


# ---------- dopasowanie ----------

class Katalog:
    """Utwory znane z bazy, wyszukiwane po uproszczonej nazwie."""

    def __init__(self, utwory: list[Utwor]):
        self.po_kluczu: dict[str, list[Utwor]] = {}
        self.po_tytule: dict[str, list[Utwor]] = {}
        for u in utwory:
            self.po_kluczu.setdefault(klucz_utworu(u.wykonawca, u.tytul), []).append(u)
            self.po_tytule.setdefault(klucz(u.tytul), []).append(u)

    def dokladnie(self, wykonawca: str, tytul: str) -> Utwor | None:
        pasuja = self.po_kluczu.get(klucz_utworu(wykonawca, tytul), [])
        if len(pasuja) > 1:  # np. wersja studyjna i „(Unplugged)": decyduje pełny zapis
            pasuja = [u for u in pasuja if u.tytul.lower() == tytul.lower()]
        return pasuja[0] if len(pasuja) == 1 else None

    def podobny(self, opis: str) -> Utwor | None:
        """Najbliższy utwór. To tylko propozycja, zawsze do sprawdzenia przez autora."""
        # Ten sam tytuł i wspólne słowo w nazwie: „Kate Bush & Peter Gabriel", „Prince And The Revolution"
        for w, t in _podzialy(opis):
            slowa = set(map(klucz, w.split())) - {"", "and"}
            pasuja = [u for u in self.po_tytule.get(klucz(t), [])
                      if slowa & set(map(klucz, u.wykonawca.split())) - {"and"}]
            if len(pasuja) == 1:
                return pasuja[0]
        plaskie = {k.replace("|", ""): k for k in self.po_kluczu}
        blisko = difflib.get_close_matches(klucz(opis), plaskie, n=1, cutoff=0.8)
        return self.po_kluczu[plaskie[blisko[0]]][0] if blisko else None


def proponuj(miejsce: int, opis: str, katalog: Katalog) -> dict:
    wiersz = {"ok": "", "miejsce": miejsce, "uwaga": "", "ze_zrodla": opis}
    podzialy = _podzialy(opis)
    trafienia = [u for w, t in podzialy if (u := katalog.dokladnie(w, t))]
    if trafienia:
        u, status = trafienia[0], PEWNE
    elif u := katalog.podobny(opis):
        status, wiersz["uwaga"] = SPRAWDZ, "podobny zapis, czy to ten utwór?"
    else:
        # Forum pisze tytuły wielkimi literami, więc zapis poprawia autor
        w, t = podzialy[0]
        u, status = Utwor(0, t.capitalize() if t.isupper() else t, w, None), NOWOSC
        wiersz["uwaga"] = "nie ma go w bazie: popraw zapis, dopisz rok"
    return wiersz | {"wykonawca": u.wykonawca, "tytul": u.tytul, "rok": u.rok or "", "status": status}


def nowe_propozycje(znalezione, katalog, czekajace, zatwierdzone, historia=(), obce=()) -> list[dict]:
    """Tylko to, czego autor jeszcze nie widział. Powtórne czytanie źródła nic nie dodaje.

    obce: wpisy spoza formatu wątku, np. czyjaś lista ulubionych. Nigdy nie są pewne.
    """
    # Odrzucone (ok = n) też zostają w pliku, więc ten sam wpis nie wróci
    widziane = {(int(w["miejsce"]), w["ze_zrodla"]) for w in [*czekajace, *historia]}
    na_stronie = {int(w["miejsce"]): klucz_utworu(w["wykonawca"], w["tytul"]) for w in zatwierdzone}
    # Miejsce albo utwór, które już raz padły, nigdy nie są „pewne". Na końcu wątku bywa tabela
    # największych skoków, w której pierwsza liczba to skok, a nie miejsce
    # Podejrzane nie blokują prawdziwych miejsc, które przyjdą później
    czynne = [w for w in czekajace if w["ok"].strip().lower() not in NIE
              and (w["status"] != PODEJRZANE or w["ok"].strip().lower() in TAK)]
    znane = [*zatwierdzone, *czynne]
    gdzie = {klucz_utworu(w["wykonawca"], w["tytul"]): int(w["miejsce"]) for w in znane}
    zajete = {int(w["miejsce"]) for w in czynne}
    nowe = []
    for miejsce, opis in znalezione:
        if (miejsce, opis) in widziane:
            continue
        widziane.add((miejsce, opis))
        w = proponuj(miejsce, opis, katalog)
        if miejsce in na_stronie:
            if na_stronie[miejsce] == klucz_utworu(w["wykonawca"], w["tytul"]):
                continue
            w["status"], w["uwaga"] = ZMIANA, "na stronie jest tu inny utwór"
        k = klucz_utworu(w["wykonawca"], w["tytul"])
        if (miejsce, opis) in obce:
            w["status"], w["uwaga"] = PODEJRZANE, "inny format niż lista w wątku, może to czyjeś typy"
        elif gdzie.get(k, miejsce) != miejsce:
            w["status"], w["uwaga"] = PODEJRZANE, f"ten utwór jest już na miejscu {gdzie[k]}"
        elif miejsce in zajete:
            w["status"], w["uwaga"] = PODEJRZANE, "na liście jest już inny utwór z tym miejscem"
        else:
            gdzie[k] = miejsce
            zajete.add(miejsce)
        nowe.append(w)
    return nowe


# ---------- akceptacja ----------

class BladListy(Exception):
    """Lista ma błędy. Strona zostaje bez zmian."""


def do_publikacji(propozycje: list[dict]) -> tuple[list[dict], list[dict]]:
    """Dzieli na (przyjęte, czekające). Niepewne wiersze przechodzą tylko z „t" w kolumnie ok."""
    zle = [w for w in propozycje if w["ok"].strip().lower() not in ("", *TAK, *NIE)]
    if zle:
        raise BladListy("\n".join(f"{w['miejsce']}. {w['tytul']}: w kolumnie ok jest „{w['ok']}”, "
                                  "a może być tylko t, n albo puste" for w in zle))
    tak = [w for w in propozycje if w["ok"].strip().lower() in TAK
           or (w["status"] == PEWNE and not w["ok"].strip())]
    czeka = [w for w in propozycje if w not in tak and not w["ok"].strip()]
    return tak, czeka


def _zapis(w: dict) -> str:
    return f"{w['wykonawca'].strip().lower()}|{w['tytul'].strip().lower()}"


def polacz(zatwierdzone: list[dict], przyjete: list[dict]) -> list[dict]:
    """Nowa pełna lista na stronę. Rzuca BladListy, gdy coś się nie zgadza.

    Kontrola obejmuje też stare wiersze, bo autor może poprawiać zatwierdzone.csv ręcznie.
    """
    bledy: list[str] = []
    stare, nowe = _sprawdzone(zatwierdzone, bledy), _sprawdzone(przyjete, bledy)
    # Przesunięcie utworu: nowa decyzja autora usuwa go ze starego miejsca
    ruszone = {_zapis(w) for w in nowe.values()}
    miejsca = {nr: w for nr, w in stare.items() if _zapis(w) not in ruszone} | nowe
    utwory: dict[str, int] = {}
    for nr, w in sorted(miejsca.items()):
        if _zapis(w) in utwory:
            bledy.append(f"{w['wykonawca']} - {w['tytul']}: na miejscach {utwory[_zapis(w)]} i {nr}")
        utwory[_zapis(w)] = nr
    if bledy:
        raise BladListy("\n".join(bledy))
    return [miejsca[nr] for nr in sorted(miejsca, reverse=True)]


def roznice(stara: list[dict], nowa: list[dict]) -> list[str]:
    """Co zniknie ze strony albo zmieni miejsce. Autor widzi to przed zgodą."""
    teraz = {_zapis(w): int(w["miejsce"]) for w in nowa}
    opisy = []
    for w in stara:
        nr = teraz.get(_zapis(w))
        if nr is None:
            opisy.append(f"Znika ze strony: {w['miejsce']}. {w['wykonawca']} - {w['tytul']}")
        elif nr != int(w["miejsce"]):
            opisy.append(f"Zmienia miejsce z {w['miejsce']} na {nr}: {w['wykonawca']} - {w['tytul']}")
    return opisy


def _sprawdzone(wiersze: list[dict], bledy: list[str]) -> dict[int, dict]:
    """{miejsce: wiersz}; każdy błąd dopisuje do listy."""
    miejsca: dict[int, dict] = {}
    for w in wiersze:
        opis = f"{w['miejsce']}. {w['wykonawca']} - {w['tytul']}"
        rok = str(w["rok"]).strip()
        if not str(w["miejsce"]).strip().isdigit() or not 1 <= int(w["miejsce"]) <= LICZBA_MIEJSC:
            bledy.append(f"{opis}: miejsce poza 1-{LICZBA_MIEJSC}")
            continue
        if not w["wykonawca"].strip() or not w["tytul"].strip():
            bledy.append(f"{opis}: brak wykonawcy lub tytułu")
        if rok and not (rok.isdigit() and 1900 <= int(rok) <= ROK):
            bledy.append(f"{opis}: podejrzany rok {rok}")
        nr = int(w["miejsce"])
        if nr in miejsca:
            bledy.append(f"{opis}: to miejsce jest na liście drugi raz")
        miejsca[nr] = {"miejsce": nr, "wykonawca": w["wykonawca"].strip(),
                       "tytul": w["tytul"].strip(), "rok": rok}
    return miejsca


def luki(lista: list[dict]) -> list[int]:
    """Brakujące miejsca między najwyższym a najniższym znanym."""
    nry = {int(w["miejsce"]) for w in lista}
    return [n for n in range(min(nry), max(nry) + 1) if n not in nry] if nry else []


# ---------- pliki ----------

def czytaj_csv(plik: Path) -> list[dict]:
    if not plik.exists():
        return []
    # Excel zapisuje polski CSV w UTF-8 albo w cp1250, zależnie od wybranego formatu
    surowe = plik.read_bytes()
    try:
        tekst = surowe.decode("utf-8-sig")
    except UnicodeDecodeError:
        tekst = surowe.decode("cp1250")
    wiersze = list(csv.DictReader(tekst.splitlines(), delimiter=";"))
    return [{k: v or "" for k, v in w.items() if k} for w in wiersze if any(w.values())]


def zapisz_csv(plik: Path, wiersze: list[dict], kolumny: list[str]) -> None:
    """Zapis przez plik obok, żeby przerwanie nie zostawiło połowy listy."""
    plik.parent.mkdir(parents=True, exist_ok=True)
    tymczasowy = plik.with_suffix(".tmp")
    with tymczasowy.open("w", encoding="utf-8-sig", newline="") as f:
        zapis = csv.DictWriter(f, kolumny, delimiter=";", extrasaction="ignore")
        zapis.writeheader()
        zapis.writerows(wiersze)
    tymczasowy.replace(plik)
