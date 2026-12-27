from src.db import connect


def test_wlasciwa_baza_ma_slownik_edycji():
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM dim_notowania")
            assert cur.fetchone()[0] >= 32
    finally:
        conn.close()
