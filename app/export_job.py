import os
import logging
from datetime import datetime

import pandas as pd
import paramiko
from sqlalchemy import create_engine, text


# ---------------- LOGGING ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

# ---------------- CONFIG ----------------
EXPORT_DIR = "/exports"

DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("DB_NAME", "fintech")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

SFTP_HOST = os.getenv("SFTP_HOST", "sftp")
SFTP_PORT = int(os.getenv("SFTP_PORT", "22"))
SFTP_USER = os.getenv("SFTP_USER", "foo")
SFTP_PASS = os.getenv("SFTP_PASS", "pass")

DB_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:5432/{DB_NAME}"

QUERY = """
SELECT
    id_transfer,
    country_code,
    destination_name,
    destination_document,
    destination_bank,
    destination_account,
    destination_amount,
    currency,
    provider_reference,
    created_at
FROM international_transfers
WHERE status_id = 5;
"""


# ---------------- EXTRACT ----------------
def extract_data():
    logging.info("Conectando a Postgres...")

    engine = create_engine(DB_URL)

    with engine.connect() as conn:
        df = pd.read_sql(text(QUERY), conn)

    logging.info("Filas extraídas: %s", len(df))
    return df


# ---------------- SAVE ----------------
def save_excel(df):
    os.makedirs(EXPORT_DIR, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fpath = f"{EXPORT_DIR}/transfers_{ts}.xlsx"

    logging.info("Guardando archivo %s", fpath)
    df.to_excel(fpath, index=False)

    return fpath


# ---------------- SFTP ----------------
def send_sftp(filepath):
    host = os.getenv("SFTP_HOST")
    port = int(os.getenv("SFTP_PORT", "22"))
    user = os.getenv("SFTP_USER")
    password = os.getenv("SFTP_PASS")

    if not host or not user or not password:
        raise RuntimeError("Variables de entorno SFTP no definidas")

    remote_dir = "/incoming"
    filename = os.path.basename(filepath)
    remote_path = f"{remote_dir}/{filename}"

    logging.info("Conectando a SFTP %s:%s", host, port)

    transport = paramiko.Transport((host, port))
    transport.connect(username=user, password=password)

    sftp = paramiko.SFTPClient.from_transport(transport)

    # asegurar que el directorio exista
    try:
        sftp.chdir(remote_dir)
    except IOError:
        logging.info("Directorio remoto no existe, creando: %s", remote_dir)
        sftp.mkdir(remote_dir)
        sftp.chdir(remote_dir)

    filename = os.path.basename(filepath)
    remote_path = f"{remote_dir}/{filename}"

    logging.info("Subiendo archivo a %s", remote_path)
    sftp.put(filepath, remote_path)
    sftp.close()
    transport.close()

    logging.info("Upload SFTP completado ✅")




# ---------------- MAIN ----------------
if __name__ == "__main__":
    df = extract_data()

    if df.empty:
        logging.info("No hay registros para exportar. Fin del job.")
    else:
        path = save_excel(df)
        send_sftp(path)
        logging.info("JOB FINALIZADO OK ✅")
