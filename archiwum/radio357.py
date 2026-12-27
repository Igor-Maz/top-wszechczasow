"""NIEAKTUALNY: strona źródłowa wygasła. Używaj src/scraper/radio357_json.py."""
import os
import logging

import requests
from bs4 import BeautifulSoup
import psycopg2
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def get_url(notowanie_id: int) -> str:
    """
    Mapowanie:
    27 -> /top/1
    28 -> /top/2
    29 -> /top/3
    30 -> /top/4
    31 -> /top/5
    """
    x = notowanie_id - 26
    return f"https://wyniki.radio357.pl/top/{x}"


def scrape_html(notowanie_id: int) -> str:
    url = get_url(notowanie_id)
    logging.info(f"Fetching HTML for notowanie_id={notowanie_id} ({url})")
    resp = requests.get(
        url,
        timeout=10,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    resp.raise_for_status()
    return resp.text


def parse_positions(html: str) -> list[dict]:
    """
    Zwraca listę słowników:
    {
        'position': int,
        'canonical_title': 'Artist - Title'
    }
    """
    soup = BeautifulSoup(html, "html.parser")
    positions: list[dict] = []

    for pos_div in soup.find_all("div", class_="position"):
        # Numer pozycji
        try:
            position = int(pos_div.text.strip())
        except ValueError:
            logging.warning(f"Could not parse position value: {pos_div.text!r}")
            continue

        # Szukamy odpowiadającego div.description
        desc_div = pos_div.find_next_sibling("div", class_="description")
        if not desc_div:
            parent = pos_div.parent
            if parent:
                desc_div = parent.find("div", class_="description")

        if not desc_div:
            logging.warning(f"No description found for position {position}")
            continue

        artist_span = desc_div.find("span", class_="artist")
        spans = desc_div.find_all("span")

        artist = artist_span.text.strip() if artist_span else "UNKNOWN"
        title = "UNKNOWN"

        if artist_span and len(spans) > 1:
            idx = spans.index(artist_span) + 1
            if idx < len(spans):
                title = spans[idx].text.strip()

        canonical_title = f"{artist} - {title}"
        positions.append(
            {
                "position": position,
                "canonical_title": canonical_title,
            }
        )

    logging.info(f"Parsed {len(positions)} positions from HTML")
    return positions


def get_or_create_song(canonical_title: str, conn) -> int:
    """
    Upsert w dim_songs po title (canonical "Artist - Title").
    Zwraca song_id.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT song_id FROM dim_songs WHERE title = %s",
            (canonical_title,),
        )
        row = cur.fetchone()
        if row:
            return row[0]

        cur.execute(
            "INSERT INTO dim_songs (title) VALUES (%s) RETURNING song_id",
            (canonical_title,),
        )
        song_id = cur.fetchone()[0]
        logging.info(f"NEW song inserted: {canonical_title} (id={song_id})")

    conn.commit()
    return song_id


def insert_position(song_id: int, notowanie_id: int, position: int, conn) -> bool:
    """
    INSERT do fact_positions.
    - punkty = 358 - position
    - rok_notowania pobierany z dim_notowania
    - ON CONFLICT DO NOTHING (wymaga unikalnego klucza na (song_id, notowanie_id, pozycja))
    Zwraca True jeśli wiersz został wstawiony, False jeśli pominięty.
    """
    punkty = 358 - position

    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO fact_positions (song_id, notowanie_id, rok_notowania, pozycja, punkty)
            SELECT %s, %s, dn.rok, %s, %s
            FROM dim_notowania dn
            WHERE dn.notowanie_id = %s
            ON CONFLICT DO NOTHING
            """,
            (song_id, notowanie_id, position, punkty, notowanie_id),
        )
        inserted = cur.rowcount

    conn.commit()
    return inserted > 0


def scrape_notowanie(notowanie_id: int, conn) -> dict:
    """
    Pełny flow dla jednego notowania:
    - pobranie HTML
    - parsowanie
    - upsert piosenek
    - insert pozycji
    """
    html = scrape_html(notowanie_id)
    positions = parse_positions(html)

    inserted_positions = 0

    for pos in positions:
        song_id = get_or_create_song(pos["canonical_title"], conn)
        if insert_position(song_id, notowanie_id, pos["position"], conn):
            inserted_positions += 1

    result = {
        "notowanie_id": notowanie_id,
        "scraped": len(positions),
        "inserted_positions": inserted_positions,
    }
    logging.info(f"Finished notowanie_id={notowanie_id}: {result}")
    return result


def main():
    conn_string = (
        f"host={os.getenv('DB_HOST')} "
        f"port={os.getenv('DB_PORT')} "
        f"dbname={os.getenv('DB_NAME')} "
        f"user={os.getenv('DB_USER')} "
        f"password={os.getenv('DB_PASSWORD')}"
    )

    logging.info("Connecting to DB")
    conn = psycopg2.connect(conn_string)

    try:
        results = []
        for notowanie_id in range(27, 32):
            try:
                res = scrape_notowanie(notowanie_id, conn)
                results.append(res)
            except Exception as e:
                logging.error(f"Error for notowanie_id={notowanie_id}: {e}")

        print("\n=== FINAL SUMMARY ===")
        for r in results:
            print(
                f"Notowanie {r['notowanie_id']}: "
                f"{r['scraped']} scraped, {r['inserted_positions']} inserted"
            )
    finally:
        conn.close()
        logging.info("DB connection closed")


if __name__ == "__main__":
    main()
