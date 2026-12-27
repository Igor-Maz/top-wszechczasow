-- Migracja 001: przygotowanie bazy pod import z JSON-a Radia 357.
-- Uruchamiana raz na bazie z lutego 2026. Nowa instalacja używa samego db/schema.sql.
BEGIN;
SET LOCAL lock_timeout = '10s';

-- Stały identyfikator utworu z radia: pozwala odróżnić np. dwa różne utwory „One".
ALTER TABLE dim_songs ADD COLUMN radio357_uuid UUID;
ALTER TABLE dim_songs ADD CONSTRAINT uq_songs_radio357_uuid UNIQUE (radio357_uuid);

-- Dekada liczona przez bazę z roku wydania (kolumna była pusta).
ALTER TABLE dim_songs DROP COLUMN dekada;
ALTER TABLE dim_songs ADD COLUMN dekada VARCHAR(10) GENERATED ALWAYS AS
    ((rok_wydania / 10 * 10)::text || '-' || (rok_wydania / 10 * 10 + 9)::text) STORED;

ALTER TABLE dim_artists ADD CONSTRAINT uq_artists_name UNIQUE (artist_name);
ALTER TABLE bridge_song_artist ADD CONSTRAINT uq_bridge_song_artist UNIQUE (song_id, artist_id);

-- Utwór może być w danej edycji tylko raz. Stary klucz dopuszczał dwa różne miejsca.
ALTER TABLE fact_positions ADD CONSTRAINT uq_song_notowanie UNIQUE (song_id, notowanie_id);
ALTER TABLE fact_positions DROP CONSTRAINT uq_song_notowanie_pozycja;

-- Poprawka: średnia na rok, a nie średnia na pojedynczy wpis.
CREATE OR REPLACE VIEW vw_artist_ranking AS
SELECT
    a.artist_name,
    SUM(fp.punkty) as total_points,
    COUNT(DISTINCT dn.rok) as lata_w_notowaniu,
    ROUND(SUM(fp.punkty)::numeric / COUNT(DISTINCT dn.rok), 1) as avg_points_per_year,
    COUNT(DISTINCT fp.song_id) as liczba_utworow
FROM fact_positions fp
JOIN dim_songs s ON fp.song_id = s.song_id
JOIN bridge_song_artist bsa ON s.song_id = bsa.song_id
JOIN dim_artists a ON bsa.artist_id = a.artist_id
JOIN dim_notowania dn ON fp.notowanie_id = dn.notowanie_id
GROUP BY a.artist_name
ORDER BY total_points DESC;

COMMIT;
