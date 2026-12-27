# Top Wszech Czasów Dashboard

Analiza pięciu edycji Topu Radia 357 (za lata 2021-2025). Projekt nieoficjalny.

Dane: publiczne [wyniki Radia 357](https://radio357.pl/top/wyniki/). Zakres i zasady: [docs/PRD.md](docs/PRD.md).

## Instalacja (PowerShell)
Wymagane: Python 3.14, PostgreSQL 18.

1. `python -m venv venv`
2. `.\venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`
4. Utwórz `.env` z polami `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`.
5. Utwórz bazę `top_wszechczasow` i wczytaj do niej `db/schema.sql`.
6. `python -m src.scraper.radio357_json`

## Najczęstsze polecenia
| Polecenie | Działanie |
|---|---|
| `python -m src.scraper.radio357_json --proba` | Pokazuje zmiany bez zapisu do bazy |
| `python -m src.scraper.radio357_json` | Pobiera dane i aktualizuje bazę |
| `python -m pytest` | Testy, na osobnej bazie tymczasowej |

## Status
- [x] Schemat i import 5 edycji: 471 utworów, 256 wykonawców, lata wydania
- [ ] Strona i PDF
- [ ] Trójka (1983, 1994-2019)
- [ ] Power BI i edycja za 2026
