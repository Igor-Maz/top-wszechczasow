import psycopg2
from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

# temp fix 
#print("DEBUG .env:")
#print(f"Host: {os.getenv('DB_HOST')}")
#print(f"User: {os.getenv('DB_USER')}")
#print(f"Pass: {'*' * len(os.getenv('DB_PASSWORD', '')) if os.getenv('DB_PASSWORD') else 'MISSING'}")

conn = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM dim_notowania;")
count = cur.fetchone()[0]
print(f"✅ DB ready: {count} notowania loaded")

cur.close()
conn.close()