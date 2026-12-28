"""Przenosi sprawdzone miejsca na stronę. Zawsze pyta, zanim coś opublikuje.

    python -m src.top6.zatwierdz              kontrola, pytanie, budowa i wysyłka
    python -m src.top6.zatwierdz --lokalnie   to samo bez wysyłki, wynik w build/index.html
    python -m src.top6.zatwierdz --proba      ćwiczenie na data/top6_proba/, wynik w build/proba.html

W do_akceptacji.csv kolumna „ok": puste = pewne wiersze przechodzą, t = tak, n = nie.
"""
import argparse
import subprocess
from pathlib import Path

import psycopg2

from src.strona import buduj, publikuj
from src.top6 import lista

PROBA = Path("data/top6_proba")


def main():
    ap = argparse.ArgumentParser(description="Akceptacja miejsc 6. Topu")
    ap.add_argument("--lokalnie", action="store_true", help="bez wysyłki do sieci")
    ap.add_argument("--proba", action="store_true", help="ćwiczenie na osobnych plikach, bez wysyłki")
    args = ap.parse_args()
    if args.proba:
        lista.FOLDER, buduj.WYNIK, args.lokalnie = PROBA, buduj.WYNIK.with_name("proba.html"), True
    plik, gotowe = lista.FOLDER / "do_akceptacji.csv", lista.FOLDER / "zatwierdzone.csv"

    propozycje, stare = lista.czytaj_csv(plik), lista.czytaj_csv(gotowe)
    try:
        przyjete, czeka = lista.do_publikacji(propozycje)
        nowa = lista.polacz(stare, przyjete)
    except lista.BladListy as e:
        raise SystemExit(f"Popraw w {plik} albo {gotowe.name}, strona bez zmian:\n{e}")

    for w in sorted(przyjete, key=lambda w: -int(w["miejsce"])):
        print(f"{int(w['miejsce']):>4}. {w['wykonawca']} - {w['tytul']} ({w['rok'] or 'brak roku'})")
    print(f"\nNowe na stronie: {len(przyjete)}, razem: {len(nowa)}, czeka na Twoją decyzję: {len(czeka)}")
    print(*lista.roznice(stare, nowa), sep="\n")
    if brak := lista.luki(nowa):
        print(f"Uwaga, brakuje miejsc: {', '.join(map(str, brak))}")
    if not nowa:
        return
    cel = "Zbudować stronę lokalnie?" if args.lokalnie else "Opublikować?"
    if input(f"{cel} [t/n] ").strip().lower() not in ("t", "tak"):
        print("Nic nie zmieniono.")
        return

    try:
        if przyjete:
            # Odrzucone i czekające zostają w pliku; przyjęte są już w zatwierdzone.csv
            lista.zapisz_csv(gotowe, nowa, lista.KOL_ZATWIERDZONE)
            historia = lista.FOLDER / "historia.csv"
            lista.zapisz_csv(historia, lista.czytaj_csv(historia) + przyjete, lista.KOL_HISTORIA)
            # Czytamy jeszcze raz, bo sprawdz mógł coś dopisać, gdy czekaliśmy na odpowiedź
            lista.zapisz_csv(plik, [w for w in lista.czytaj_csv(plik) if w not in przyjete],
                             lista.KOL_PROPOZYCJE)
        buduj.main()
        if not args.lokalnie:
            publikuj.publikuj()
    except PermissionError as e:
        raise SystemExit(f"Zamknij {Path(e.filename).stem}.csv w Excelu i uruchom jeszcze raz")
    except psycopg2.Error as e:
        raise SystemExit(f"NIE OPUBLIKOWANO, baza nie działa: {e}\nLista jest zapisana. Włącz bazę i uruchom jeszcze raz")
    except (publikuj.ZlaStrona, subprocess.SubprocessError) as e:
        raise SystemExit(f"NIE OPUBLIKOWANO: {e}\nLista jest zapisana, uruchom jeszcze raz")


if __name__ == "__main__":
    main()
