# Top Wszech Czasów: zasady pracy

Strona z historią Topu Radia 357 i Topu Trójki. Najpierw przeczytaj `docs/PRD.md` i `docs/decisions.md`.

## Dokumentacja jest częścią zmiany
Zmiana nie jest skończona, dopóki dokumenty nie opisują nowego stanu. Aktualizuj je w tym samym commicie, bez przypominania:

| Plik | Kiedy |
|---|---|
| `README.md` | Zmienia się instalacja, polecenie, źródło danych lub status |
| `docs/PRD.md` | Zmienia się zakres, widok, zasada danych lub plan |
| `docs/decisions.md` | Zapada decyzja. Nowy wiersz na końcu; starą oznacz „zastąpiona przez Dxx" |
| `docs/glossary.md` | Pojawia się nowe pojęcie albo zmienia się znaczenie |
| `docs/lessons-learned.md` | Coś zaskoczyło, zepsuło się lub zadziałało wyjątkowo dobrze |
| `archiwum/README.md` | Plik trafia do archiwum |

Na końcu odpowiedzi napisz jednym zdaniem, które dokumenty się zmieniły.

## Polecenia
- Python: `./venv/Scripts/python.exe`
- Testy: `python -m pytest`
- Budowa strony: `python -m src.strona.buduj` (szablon `src/strona/szablon.html`). Dwie wersje: `build/index.html` na stronę, z odtwarzaczem Apple, i `build/index-artefakt.html` do artefaktu, z YouTube. Mają różnić się tylko ▶
- Publikacja: `python -m src.strona.publikuj` (Cloudflare), zapas `--zapas` (GitHub Pages). Adres publiczny: https://toptopow.pages.dev, działa od 29.12.2026. Skrypt pyta „t/n", a zgodę na publikację daje autor. Zapas jeszcze nieużywany (`docs/decyzja-publikacja.md`)
- 6. Top na żywo: `python -m src.top6.sprawdz`, potem `python -m src.top6.zatwierdz`. Listę zatwierdza autor, nie Claude
- Draft dla testerów, publiczny, stały link, teraz 1.4: https://claude.ai/artifact/4iA7XF3PfB16vHEkPJ7wgu
- Obieg wersji (D83): zmiany w trakcie pracy trafiają tylko do tego draftu, nadpisywanego pod tym samym linkiem i z numerem nowej wersji. Bez osobnych artefaktów do podglądu. Gdy autor zaakceptuje i każe wypchnąć na GitHub, ta sama wersja idzie też na stronę; `main` i toptopow.pages.dev są zawsze równe
- Szkic z symulacją 6. Topu, prywatny, wzór trybu na żywo: https://claude.ai/artifact/VmpRt6Tw1VwE6XcM4UXKtc
- Odsłuch: `python -m src.odsluch.dopasuj` dopisuje nowe utwory do listy Apple Music `src/odsluch/apple.csv`. Autor przesłuchał listę, więc istniejące wiersze zostają bez zmian
- Strony 1.0 nie zmieniaj, służy do porównania: https://claude.ai/artifact/6bszqKu5UsFhBk8zNaA8g1 (kopia: `archiwum/strona-1.0.html`)

## Granice
- Repo jest publiczne. Nie commituj `.env`, `powerbi/` ani `docs/Windows 11 Developer Environment.docx`. Nie wypisuj haseł.
- Commit lokalny jest w porządku, push dopiero po zgodzie autora.
- Nieaktualne pliki przenoś do `archiwum/`, nie usuwaj.
- Przed zmianą w bazie: kopia do `../top_wszechczasow_backup/` i próba na bazie tymczasowej.
- Z API radia tylko publiczne wyniki (`/results/public`).
- Poza folder projektu zaglądaj dopiero po pytaniu.

## Współpraca
- Zanim powiesz „działa", sprawdź: testy, liczby porównane z bazą, strona na szerokości 360 px i komputera.
- Słaby pomysł kwestionuj wyraźnie i na liczbach. Nie wycofuj zastrzeżenia bez nowych danych.
- Nową dużą wersję zaczynaj skillem `architekt`, a zamykaj skillem `wydanie`.
- Subagent `straznik` to wyjątek, nie rutyna. To projekt hobbystyczny, bez cudzych danych, a kontrola kosztuje czas i tokeny. Zaproponuj go jednym zdaniem i poczekaj na zgodę tylko, gdy:
  - zmiana może trwale zepsuć prawdziwą bazę albo dotyczy haseł lub dostępu,
  - wychodzi duża wersja z nowym mechanizmem, nie same poprawki.
  W pozostałych przypadkach, także przy małym pushu, wystarczą testy.
- Gdy prośba łamie ustaloną kolejność planu, przypomnij o tym jednym zdaniem, zanim zaczniesz.
