import psycopg2
import os

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "postgres"),   # 👈 NOMBRE DEL SERVICE
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "fintech"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
    )
