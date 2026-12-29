# Top Wszech Czasów Dashboard

Analiza Topu Radia 357 (2021-2025) i Trójkowego Topu Wszech Czasów (1983, 1994-2019). Projekt nieoficjalny.

Dane: publiczne [wyniki Radia 357](https://radio357.pl/top/wyniki/), archiwum audycji Marka Niedźwieckiego (lpmn.pl) i strona Trójki. Kraje i albumy: Wikidata, iTunes i ręczna kontrola. Dokumentacja: [PRD](docs/PRD.md), [decyzje](docs/decisions.md), [słownik](docs/glossary.md), [wnioski](docs/lessons-learned.md).

## Instalacja (PowerShell)
Wymagane: Python 3.14, PostgreSQL 18.

1. `python -m venv venv`
2. `.\venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`
4. Utwórz `.env` z polami `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.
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
| `python -m src.strona.buduj` | Buduje stronę dla rodziny do `build/index.html` |
| `python -m pytest` | Testy: dane na osobnej bazie tymczasowej, klikanie po stronie w Edge |

## Status
- [x] Schemat i import 5 edycji: 471 utworów, 256 wykonawców, lata wydania
- [x] Import Trójki: 27 edycji, 182 utwory wspólne z 357, 178 nowych
- [x] Strona, wersja 1.0 (27.12.2026): Radio 357, Trójka i Łącznie
- [x] Strona, wersja 1.1 (28.12.2026, tag `v1.1.0`): trzy poziomy zakładek, nowości, powroty, skoki, „co było na tym miejscu", wiek utworu, przewodnik, rankingi krajów i albumów, wspólna oś edycji obu radiów, jasny i ciemny motyw, wersja angielska, okno „O stronie"
- [x] Strona, wersja 1.2 (29.12.2026, tag `v1.2.0`): nowa nazwa, kolory zmian miejsc, rok 2020, czytelna oś lat, test klikania
- [ ] Strona, wersja 1.3: 6. Top na żywo (w budowie, osobna gałąź), potem import edycji za 2026
- [ ] Power BI (styczeń)
