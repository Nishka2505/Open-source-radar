import datetime
from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator

default_settings = {
    "retries": 2,
    "retry_delay": datetime.timedelta(minutes=5),
}

with DAG(
    dag_id="radar_pipeline",
    start_date=datetime.datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    default_args=default_settings,
) as radar_dag:

    extract_task = BashOperator(
        task_id="extract",
        bash_command="cd /opt/airflow/project && python src/extract.py",
    )

    transform_task = BashOperator(
        task_id="transform",
        bash_command="cd /opt/airflow/project && python src/transform.py",
    )

    quality_check_task = BashOperator(
        task_id="quality_check",
        bash_command="cd /opt/airflow/project && python src/quality.py clean_file",
        retries=0,
    )

    load_task = BashOperator(
        task_id="load",
        bash_command="cd /opt/airflow/project && python src/load.py",
    )

    health_task = BashOperator(
        task_id="health_score",
        bash_command="cd /opt/airflow/project && python src/repo_health.py",
    )

    score_check_task = BashOperator(
        task_id="quality_check_scores",
        bash_command="cd /opt/airflow/project && python src/quality.py health_scores",
        retries=0,
    )

    extract_task >> transform_task >> quality_check_task >> load_task >> health_task >> score_check_task