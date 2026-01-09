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

# Transferencias internacionales en estado 5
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
WHERE status_id = 5
  AND country_code IN ('CH', 'UY', 'PE');
"""

# carpeta SFTP por país
EXPORT_RULES = {
    "CH": "/incoming/chile",
    "UY": "/incoming/uruguay",
    "PE": "/incoming/peru",
}


# ---------------- EXTRACT ----------------
def extract_data():
    logging.info("Conectando a Postgres...")

    engine = create_engine(DB_URL)

    with engine.connect() as conn:
        df = pd.read_sql(text(QUERY), conn)

    logging.info("Filas extraídas: %s", len(df))
    return df


# ---------------- SPLIT ----------------
def split_data(df: pd.DataFrame):
    return {
        "CH": df[df["country_code"] == "CH"],
        "UY": df[df["country_code"] == "UY"],
        "PE": df[df["country_code"] == "PE"],
    }


# ---------------- SAVE ----------------
def save_excel(df, country_code):
    os.makedirs(EXPORT_DIR, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fpath = f"{EXPORT_DIR}/transfers_{country_code}_{ts}.xlsx"

    logging.info("Guardando archivo %s", fpath)
    df.to_excel(fpath, index=False)

    return fpath


# ---------------- SFTP ----------------
def send_sftp(filepath, remote_dir):
    if not SFTP_HOST or not SFTP_USER or not SFTP_PASS:
        raise RuntimeError("Variables de entorno SFTP no definidas")

    filename = os.path.basename(filepath)
    remote_path = f"{remote_dir}/{filename}"

    logging.info("Conectando a SFTP %s:%s", SFTP_HOST, SFTP_PORT)

    transport = paramiko.Transport((SFTP_HOST, SFTP_PORT))
    transport.connect(username=SFTP_USER, password=SFTP_PASS)

    sftp = paramiko.SFTPClient.from_transport(transport)

    # mkdir -p remoto
    try:
        sftp.chdir(remote_dir)
    except IOError:
        logging.info("Creando directorio remoto: %s", remote_dir)
        _mkdir_p(sftp, remote_dir)

    logging.info("Subiendo archivo a %s", remote_path)
    sftp.put(filepath, remote_path)

    sftp.close()
    transport.close()

    logging.info("Upload SFTP completado ✅")


def _mkdir_p(sftp, remote_directory):
    dirs = []
    while len(remote_directory) > 1:
        dirs.append(remote_directory)
        remote_directory, _ = os.path.split(remote_directory)
    dirs.reverse()

    for d in dirs:
        try:
            sftp.stat(d)
        except IOError:
            sftp.mkdir(d)


# ---------------- MAIN ----------------
if __name__ == "__main__":
    df = extract_data()

    if df.empty:
        logging.info("No hay transferencias para exportar. Fin del job.")
        exit(0)

    datasets = split_data(df)

    for country, sub_df in datasets.items():
        if sub_df.empty:
            logging.info("No hay registros para %s", country)
            continue

        path = save_excel(sub_df, country)
        remote_dir = EXPORT_RULES[country]
        send_sftp(path, remote_dir)

    logging.info("JOB FINALIZADO OK ✅")
