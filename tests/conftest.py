"""Testy z bazą działają na osobnej, tymczasowej bazie. Właściwej nie dotykają."""
import uuid
from pathlib import Path

import pytest

from src.db import connect

# Stare skrypty czytają wygasłą stronę HTML już przy imporcie pliku.
collect_ignore = ["test_scraper.py", "test_scraper_full.py"]


@pytest.fixture
def baza():
    nazwa = f"top_test_{uuid.uuid4().hex[:10]}"
    admin = connect("postgres")
    admin.autocommit = True
    admin.cursor().execute(f'CREATE DATABASE "{nazwa}"')
    conn = connect(nazwa)
    try:
        conn.cursor().execute(Path("db/schema.sql").read_text(encoding="utf-8"))
        conn.commit()
        yield conn
    finally:
        conn.close()
        admin.cursor().execute(f'DROP DATABASE "{nazwa}"')
        admin.close()
