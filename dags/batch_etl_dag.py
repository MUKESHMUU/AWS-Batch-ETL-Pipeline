from airflow import DAG
from datetime import datetime,timedelta
from etl.extract import extract_data
from etl.transform import transform_data
from etl.load import load_data
from airflow.operator.python import PythonOperator

default_args = {
    'owner': 'Mukesh',
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
    'email_on_failure': True,
    'email':['mukesh3122004@gmail.com']
}

with DAG(
    dag_id='batch_etl_dag',
    default_args=default_args,
    start_date=datetime(2026, 2, 15),
    schedule_interval="@daily",
    catchup=False,
    tags=['etl','batch','aws']
) as dag:

    extract = PythonOperator(
        task_id = 'extract',
        python_callable = extract_data,
        op_args = ["{{ ti.xcom_pull(task_ids='extract_data') }}"]
    )

    transform = PythonOperator(
        task_id='transform',
        python_callable = transform_data,
        op_args = ["{{ ti.xcom_pull(task_ids='transform_data') }}"]
    )

    load = PythonOperator(
        task_id = 'load',
        python_callable = load_data,
        op_args = ["{{ ti.xcom_pull(task_ids='load_data') }}"]
    )

    extract >> transform >> load