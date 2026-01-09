import os
import time
import random
from datetime import datetime, timedelta

from sqlalchemy import create_engine, text

# Espera a que Postgres esté listo (docker)
time.sleep(5)

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("DB_NAME", "fintech")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

DB_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:5432/{DB_NAME}"

print("⏳ Conectando a Postgres...")
engine = create_engine(DB_URL)

with engine.begin() as conn:
    print("🧨 Borrando tabla si existe...")
    conn.execute(text("DROP TABLE IF EXISTS international_transfers;"))

    print("📦 Creando tabla international_transfers...")
    conn.execute(text("""
        CREATE TABLE international_transfers (
            id_transfer SERIAL PRIMARY KEY,
            country_code VARCHAR(2),
            status_id INTEGER,
            destination_name TEXT,
            destination_document TEXT,
            destination_bank TEXT,
            destination_account TEXT,
            destination_amount NUMERIC,
            currency VARCHAR(3),
            provider_reference TEXT,
            created_at TIMESTAMP
        );
    """))

    print("🧪 Insertando datos fake...")
    countries = ["CH", "PE", "UY"]

    for i in range(1, 51):
        conn.execute(text("""
            INSERT INTO international_transfers (
                country_code, status_id, destination_name, destination_document,
                destination_bank, destination_account, destination_amount,
                currency, provider_reference, created_at
            )
            VALUES (
                :country, 5, :name, :doc, 'Banco Demo', :acc, :amt,
                'USD', :ref, :created
            );
        """), {
            "country": random.choice(countries),
            "name": f"Destinatario {i}",
            "doc": f"DOC{i:05}",
            "acc": f"ACC{i:010}",
            "amt": round(random.uniform(50, 8000), 2),
            "ref": f"REF{i:06}",
            "created": datetime.now() - timedelta(hours=i),
        })

print("✅ Base de datos inicializada con transferencias fake")
