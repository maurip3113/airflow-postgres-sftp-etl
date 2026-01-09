from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator


default_args = {
    "owner": "airflow",
    "retries": 3,
    "retry_delay": timedelta(minutes=2),
}


with DAG(
    dag_id="fintech_export_daily",
    start_date=datetime(2026, 1, 9),
    schedule_interval="@hourly",
    catchup=False,
    default_args=default_args,
    tags=["fintech", "export"],
) as dag:

    run_export_job = BashOperator(
        task_id="run_export_job",
        bash_command="python /app/export_job.py",
    )

    run_export_job
