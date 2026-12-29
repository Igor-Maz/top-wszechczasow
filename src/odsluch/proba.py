"""Próba odtwarzacza Apple Music, bez wpływu na zwykłą stronę.

    python -m src.odsluch.proba

build/odsluch-apple.html: 18 utworów z apple_proba.csv ma odtwarzacz, reszta jak zwykle otwiera YouTube.
Próbka od razu pokazuje pierwszy utwór z listy, a pasek na dole prowadzi do pozostałych.
"""
import csv
import html
from pathlib import Path

from src.db import connect
from src.strona import buduj

LISTA = Path(__file__).with_name("apple_proba.csv")
WYNIK = Path("build/odsluch-apple.html")
WYBOR = """<style>#back{margin-bottom:56px}</style><div style="position:fixed;z-index:9;inset:auto 0 0;padding:6px 12px;background:#f8f3ee;color:#161416;display:flex;gap:10px;align-items:center;font-size:15px">
<label for="proba"><b>Apple: %d utworów</b></label><select id="proba" style="flex:1;min-width:0;height:44px;color:#161416;background:#fff">%s</select></div>
<script>const P=document.getElementById('proba');P.onchange=()=>{const o=P.selectedOptions[0],q=document.getElementById('q');q.value=o.dataset.q;q.dispatchEvent(new Event('input',{bubbles:true}));const w=()=>document.querySelector(`#res [data-pick="${o.value}"]`);document.getElementById('more-res')?.click();w()?.click()};P.onchange()</script></body>"""


def czytaj(utwory: list[list]) -> list[dict]:
    """Lista próbna. Rzuca błąd, gdy numer w pliku nie pasuje do utworu w bazie."""
    znane = {u[0]: (u[2], u[1]) for u in utwory}
    with LISTA.open(encoding="utf-8", newline="") as f:
        wiersze = list(csv.DictReader(f, delimiter=";"))
    for w in wiersze:
        if znane.get(int(w["song_id"])) != (w["wykonawca"], w["tytul"]):
            raise ValueError(f"Inny utwór w bazie: {w['song_id']} {w['wykonawca']} - {w['tytul']}")
        if not w["adres"].startswith("pl/album/") or "?i=" not in w["adres"]:
            raise ValueError(f"Zły adres: {w['adres']}")
    return wiersze


def zbuduj(szablon: str, utwory: list[list]) -> str:
    lista = czytaj(utwory)
    apple = buduj.zloz(szablon, utwory, odsluch={"apple": {w["song_id"]: w["adres"] for w in lista}})
    opcje = "".join(f'<option value="{w["song_id"]}" data-q="{html.escape(w["wykonawca"] + " " + w["tytul"])}">'
                    f'{html.escape(w["wykonawca"] + " - " + w["tytul"])}</option>' for w in lista)
    return apple.replace("</body>", WYBOR % (len(lista), opcje))


def main():
    conn = connect()
    try:
        utwory = buduj.pobierz(conn)
    finally:
        conn.close()
    WYNIK.parent.mkdir(exist_ok=True)
    WYNIK.write_text(zbuduj(buduj.SZABLON.read_text(encoding="utf-8"), utwory), encoding="utf-8")
    print(WYNIK)


if __name__ == "__main__":
    main()
