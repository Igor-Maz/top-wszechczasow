-- db/schema.sql
-- Top Wszechczasów — Star Schema v1.2
-- Igor Mazgaj 2026

-- Plik jest w UTF-8. Bez tej linii psql na Windows psuje polskie znaki.
SET client_encoding = 'UTF8';

-- ========================================
-- DIMENSIONS (wymiary)
-- ========================================

-- 1. Master table dla wszystkich notowań (357 + Trójka)
CREATE TABLE dim_notowania (
    notowanie_id INTEGER PRIMARY KEY,
    origin VARCHAR(50) NOT NULL,
    nazwa VARCHAR(100) NOT NULL,
    rok INTEGER NOT NULL,
    liczba_miejsc INTEGER NOT NULL -- długość listy: 357, 100 lub 85 (rok 1983, z remisami)
);

-- 2. Utwory
CREATE TABLE dim_songs (
    song_id SERIAL PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    rok_wydania INTEGER,
    album VARCHAR(500),
    dlugosc_ms INTEGER,
    label_id INTEGER,
    spotify_track_id VARCHAR(50),
    -- stały identyfikator utworu z radia (rozróżnia utwory o tym samym tytule)
    radio357_uuid UUID CONSTRAINT uq_songs_radio357_uuid UNIQUE,
    -- liczona przez bazę, np. 1975 -> '1970-1979'
    dekada VARCHAR(10) GENERATED ALWAYS AS
        ((rok_wydania / 10 * 10)::text || '-' || (rok_wydania / 10 * 10 + 9)::text) STORED,
    -- ID utworu w archiwum lpmn.pl; ujemne: dodany ręcznie
    lpmn_id INTEGER CONSTRAINT uq_songs_lpmn_id UNIQUE
);

-- 3. Artyści
CREATE TABLE dim_artists (
    artist_id SERIAL PRIMARY KEY,
    artist_name VARCHAR(300) NOT NULL CONSTRAINT uq_artists_name UNIQUE,
    kraj VARCHAR(50),
    spotify_artist_id VARCHAR(50)
);

-- 4. Gatunki
CREATE TABLE dim_genres (
    genre_id SERIAL PRIMARY KEY,
    genre_name VARCHAR(100) NOT NULL
);

-- 5. Wytwórnie
CREATE TABLE dim_labels (
    label_id SERIAL PRIMARY KEY,
    label_name VARCHAR(200) NOT NULL,
    label_type VARCHAR(20)
);

-- ========================================
-- BRIDGE TABLES (many-to-many)
-- ========================================

CREATE TABLE bridge_song_artist (
    song_artist_id SERIAL PRIMARY KEY,
    song_id INTEGER NOT NULL REFERENCES dim_songs(song_id),
    artist_id INTEGER NOT NULL REFERENCES dim_artists(artist_id),
    CONSTRAINT uq_bridge_song_artist UNIQUE (song_id, artist_id)
);

CREATE TABLE bridge_song_genre (
    song_genre_id SERIAL PRIMARY KEY,
    song_id INTEGER NOT NULL REFERENCES dim_songs(song_id),
    genre_id INTEGER NOT NULL REFERENCES dim_genres(genre_id)
);

-- ========================================
-- FACT TABLE
-- ========================================

CREATE TABLE fact_positions (
    position_id SERIAL PRIMARY KEY,
    song_id INTEGER NOT NULL REFERENCES dim_songs(song_id),
    notowanie_id INTEGER NOT NULL REFERENCES dim_notowania(notowanie_id),
    rok_notowania INTEGER NOT NULL,
    pozycja INTEGER NOT NULL,
    punkty INTEGER NOT NULL,
    liczba_glosow INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- utwór może być w danej edycji tylko raz
    CONSTRAINT uq_song_notowanie UNIQUE (song_id, notowanie_id)
);

-- ========================================
-- INDEXES (PowerBI performance)
-- ========================================

CREATE INDEX idx_fact_song ON fact_positions(song_id);
CREATE INDEX idx_fact_notowanie ON fact_positions(notowanie_id);
CREATE INDEX idx_fact_rok ON fact_positions(rok_notowania);
CREATE INDEX idx_songs_title ON dim_songs(title);
CREATE INDEX idx_artists_name ON dim_artists(artist_name);

-- ========================================
-- MASTER DATA: Wszystkie notowania 1983-2025
-- ========================================

INSERT INTO dim_notowania (notowanie_id, origin, nazwa, rok, liczba_miejsc) VALUES
-- Radio 357
(27, 'Radio 357', 'Top Radia 357 - Notowanie #1', 2021, 357),
(28, 'Radio 357', 'Top Radia 357 - Notowanie #2', 2022, 357),
(29, 'Radio 357', 'Top Radia 357 - Notowanie #3', 2023, 357),
(30, 'Radio 357', 'Top Radia 357 - Notowanie #4', 2024, 357),
(31, 'Radio 357', 'Top Radia 357 - Notowanie #5', 2025, 357),

-- Program Trzeci Polskiego Radia (Trójka)
(0,  'Program Trzeci Polskiego Radia', '0. Trójkowy Top Wszech Czasów', 1983, 85),
(1,  'Program Trzeci Polskiego Radia', '1. Trójkowy Top Wszech Czasów', 1994, 100),
(2,  'Program Trzeci Polskiego Radia', '2. Trójkowy Top Wszech Czasów', 1995, 100),
(3,  'Program Trzeci Polskiego Radia', '3. Trójkowy Top Wszech Czasów', 1996, 100),
(4,  'Program Trzeci Polskiego Radia', '4. Trójkowy Top Wszech Czasów', 1997, 100),
(5,  'Program Trzeci Polskiego Radia', '5. Trójkowy Top Wszech Czasów', 1998, 100),
(6,  'Program Trzeci Polskiego Radia', '6. Trójkowy Top Wszech Czasów', 1999, 100),
(7,  'Program Trzeci Polskiego Radia', '7. Trójkowy Top Wszech Czasów', 2000, 100),
(8,  'Program Trzeci Polskiego Radia', '8. Trójkowy Top Wszech Czasów', 2001, 100),
(9,  'Program Trzeci Polskiego Radia', '9. Trójkowy Top Wszech Czasów', 2002, 100),
(10, 'Program Trzeci Polskiego Radia', '10. Trójkowy Top Wszech Czasów', 2003, 100),
(11, 'Program Trzeci Polskiego Radia', '11. Trójkowy Top Wszech Czasów', 2004, 100),
(12, 'Program Trzeci Polskiego Radia', '12. Trójkowy Top Wszech Czasów', 2005, 100),
(13, 'Program Trzeci Polskiego Radia', '13. Trójkowy Top Wszech Czasów', 2006, 100),
(14, 'Program Trzeci Polskiego Radia', '14. Trójkowy Top Wszech Czasów', 2007, 100),
(15, 'Program Trzeci Polskiego Radia', '15. Trójkowy Top Wszech Czasów', 2008, 100),
(16, 'Program Trzeci Polskiego Radia', '16. Trójkowy Top Wszech Czasów', 2009, 100),
(17, 'Program Trzeci Polskiego Radia', '17. Trójkowy Top Wszech Czasów', 2010, 100),
(18, 'Program Trzeci Polskiego Radia', '18. Trójkowy Top Wszech Czasów', 2011, 100),
(19, 'Program Trzeci Polskiego Radia', '19. Trójkowy Top Wszech Czasów', 2012, 100),
(20, 'Program Trzeci Polskiego Radia', '20. Trójkowy Top Wszech Czasów', 2013, 100),
(21, 'Program Trzeci Polskiego Radia', '21. Trójkowy Top Wszech Czasów', 2014, 100),
(22, 'Program Trzeci Polskiego Radia', '22. Trójkowy Top Wszech Czasów', 2015, 100),
(23, 'Program Trzeci Polskiego Radia', '23. Trójkowy Top Wszech Czasów', 2016, 100),
(24, 'Program Trzeci Polskiego Radia', '24. Trójkowy Top Wszech Czasów', 2017, 100),
(25, 'Program Trzeci Polskiego Radia', '25. Trójkowy Top Wszech Czasów', 2018, 100),
(26, 'Program Trzeci Polskiego Radia', '26. Trójkowy Top Wszech Czasów', 2019, 100);

-- ========================================
-- VIEWS dla PowerBI (gotowe do analityki)
-- ========================================

CREATE VIEW vw_artist_ranking AS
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

-- ========================================
-- COMMENTS (dokumentacja)
-- ========================================
COMMENT ON TABLE dim_notowania IS 'Master table dla wszystkich topów wszechczasów (357 + Trójka)';
COMMENT ON COLUMN fact_positions.liczba_glosow IS 'Future: liczba głosów (jeśli dostępne)';
