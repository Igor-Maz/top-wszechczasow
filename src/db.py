"""Połączenie z bazą. Dane logowania czytamy z .env i nigdy ich nie logujemy."""
import os

import psycopg2
from dotenv import load_dotenv


def connect(dbname: str | None = None):
    load_dotenv()
    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=dbname or os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=8,
    )
