-- Migracja 002: miejsce na dane Trójkowego Topu Wszech Czasów.
-- Plik jest w UTF-8. Bez tej linii psql na Windows psuje polskie znaki.
SET client_encoding = 'UTF8';
BEGIN;
SET LOCAL lock_timeout = '10s';

-- ID utworu w archiwum lpmn.pl. Ujemne: utwór spoza archiwum, dodany ręcznie.
ALTER TABLE dim_songs ADD COLUMN lpmn_id INTEGER;
ALTER TABLE dim_songs ADD CONSTRAINT uq_songs_lpmn_id UNIQUE (lpmn_id);

-- Długość listy, potrzebna do porównywania edycji. 1983: 85 miejsc z remisami.
ALTER TABLE dim_notowania ADD COLUMN liczba_miejsc INTEGER;
UPDATE dim_notowania SET liczba_miejsc =
    CASE WHEN origin = 'Radio 357' THEN 357 WHEN rok = 1983 THEN 85 ELSE 100 END;
ALTER TABLE dim_notowania ALTER COLUMN liczba_miejsc SET NOT NULL;

-- Naprawa polskich znaków popsutych przy pierwszym wczytaniu schema.sql w lutym 2026.
UPDATE dim_notowania SET nazwa = notowanie_id || '. Trójkowy Top Wszech Czasów'
    WHERE origin = 'Program Trzeci Polskiego Radia';
COMMENT ON TABLE dim_notowania IS 'Master table dla wszystkich topów wszechczasów (357 + Trójka)';
COMMENT ON COLUMN fact_positions.liczba_glosow IS 'Future: liczba głosów (jeśli dostępne)';

-- Ranking osobno dla każdego radia. Bez tego punkty 357 i Trójki by się zsumowały.
CREATE OR REPLACE VIEW vw_artist_ranking AS
SELECT
    a.artist_name,
    SUM(fp.punkty) as total_points,
    COUNT(DISTINCT dn.rok) as lata_w_notowaniu,
    ROUND(SUM(fp.punkty)::numeric / COUNT(DISTINCT dn.rok), 1) as avg_points_per_year,
    COUNT(DISTINCT fp.song_id) as liczba_utworow,
    dn.origin
FROM fact_positions fp
JOIN dim_songs s ON fp.song_id = s.song_id
JOIN bridge_song_artist bsa ON s.song_id = bsa.song_id
JOIN dim_artists a ON bsa.artist_id = a.artist_id
JOIN dim_notowania dn ON fp.notowanie_id = dn.notowanie_id
GROUP BY a.artist_name, dn.origin
ORDER BY total_points DESC;

COMMIT;
