# Top Wszech Czasów Dashboard

Analiza Topu Radia 357 (2021-2025) i Trójkowego Topu Wszech Czasów (1983, 1994-2019). Projekt nieoficjalny.

Dane: publiczne [wyniki Radia 357](https://radio357.pl/top/wyniki/), archiwum audycji Marka Niedźwieckiego (lpmn.pl) i strona Trójki. Kraje i albumy: Wikidata, iTunes i ręczna kontrola. Odsłuch: [odtwarzacz Apple Music i link do YouTube](docs/decyzja-odsluch.md). **Strona: [toptopow.pages.dev](https://toptopow.pages.dev)** ([jak powstała](docs/decyzja-publikacja.md)). Dokumentacja: [PRD](docs/PRD.md), [decyzje](docs/decisions.md), [słownik](docs/glossary.md), [wnioski](docs/lessons-learned.md).

## Instalacja (PowerShell)
Wymagane: Python 3.14, PostgreSQL 18.

1. `python -m venv venv`
2. `.\venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`
4. Utwórz `.env` z polami `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`. Do publikacji także `CLOUDFLARE_PROJEKT` (nazwa projektu, `toptopow`) i Node.js 22 lub nowszy.
5. Utwórz bazę `top_wszechczasow` i wczytaj do niej `db/schema.sql`.
6. `python -m src.scraper.radio357_json`
7. `python -m src.scraper.trojka_import`
8. `python -m src.scraper.kraje_albumy`

## Najczęstsze polecenia
| Polecenie | Działanie |
|---|---|
| `python -m src.scraper.radio357_json --proba` | Pokazuje zmiany bez zapisu do bazy |
| `python -m src.scraper.radio357_json` | Pobiera dane i aktualizuje bazę |
| `python -m src.scraper.trojka_import` | Wczytuje 27 edycji Trójki |
| `python -m src.scraper.kraje_albumy` | Wpisuje kraje i albumy z `db/korekty/*.csv`; wypisuje, czego brakuje |
| `python -m src.strona.buduj` | Buduje dwie wersje: `build/index.html` na własną stronę (odtwarzacz Apple) i `build/index-artefakt.html` do artefaktu Claude (link do YouTube) |
| `python -m src.odsluch.dopasuj` | Dopisuje nowe utwory do listy Apple Music `src/odsluch/apple.csv`, istniejących wierszy nie zmienia; pusta lista to ok. 35 minut |
| `python -m src.strona.publikuj` | Wysyła stronę na Cloudflare Pages; `--zapas` na GitHub Pages |
| `python -m src.top6.sprawdz --watek URL` | 6. Top: co 15 minut szuka nowych miejsc na forum LP3 i dopisuje je do akceptacji |
| `python -m src.top6.sprawdz --plik lista.txt` | To samo z wklejonej listy |
| `python -m src.top6.zatwierdz` | Pokazuje przyjęte miejsca, pyta o zgodę, buduje i publikuje; `--lokalnie` bez wysyłki, `--proba` ćwiczenie na osobnych plikach |
| `python -m pytest` | Testy: dane na osobnej bazie tymczasowej, klikanie po stronie w Edge |

### Akceptacja miejsc 6. Topu
Otwórz `data/top6/do_akceptacji.csv` w Excelu, sprawdź wiersze i zamknij plik przed zatwierdzeniem.

| Kolumna `ok` | Znaczenie |
|---|---|
| pusta | Wiersz „pewne" przejdzie, każdy inny czeka |
| `t` | Przyjmij, także po Twojej poprawce |
| `n` | Odrzuć i nie pokazuj ponownie |

„PODEJRZANE" to zwykle tabela skoków albo czyjeś typy z forum. Możesz je zostawić.

Błąd na stronie: popraw wiersz w `data/top6/zatwierdzone.csv` i uruchom `zatwierdz` jeszcze raz. Skrypt sprawdzi całą listę.

## Status
- [x] Schemat i import 5 edycji: 471 utworów, 256 wykonawców, lata wydania
- [x] Import Trójki: 27 edycji, 182 utwory wspólne z 357, 178 nowych
- [x] Strona, wersja 1.0 (27.12.2026): Radio 357, Trójka i Łącznie
- [x] Strona, wersja 1.1 (28.12.2026, tag `v1.1.0`): trzy poziomy zakładek, nowości, powroty, skoki, „co było na tym miejscu", wiek utworu, przewodnik, rankingi krajów i albumów, wspólna oś edycji obu radiów, jasny i ciemny motyw, wersja angielska, okno „O stronie"
- [x] Strona, wersja 1.2 (29.12.2026, tag `v1.2.0`): nowa nazwa, kolory zmian miejsc, rok 2020, czytelna oś lat, test klikania
- [x] Strona, wersja 1.3 (29.12.2026, tag `v1.3.0`): odsłuch piosenek, wyszukiwarka ze strzałkami i w obrębie rankingu, zapowiedź 6. Topu i tryb na żywo gotowy na 1-3.01.2027
- [x] Własna strona internetowa (29.12.2026): https://toptopow.pages.dev, Cloudflare Pages
- [x] Statystyki odwiedzin Cloudflare i sekcja „Prywatność" w „O stronie" (30.12.2026)
- [ ] Zapasowa kopia na GitHub Pages
- [x] Strona, wersja 1.4 (31.12.2026, tag `v1.4.0`): podpisy stacji na wykresie, poprawka w instrukcji
- [ ] Strona, wersja 1.5 (w pracy, od 2.01.2027): 6. Top na żywo na stronie (miejsca 316-183, stan na 2.01, 12:00), potem import edycji za 2026
- [ ] Power BI (styczeń)
