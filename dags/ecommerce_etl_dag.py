from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys
sys.path.insert(0, '/opt/airflow/src')

from extract import extract_all
from transform import transform_all
from load import load_all

default_args = {
    'owner': 'andrew',
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email_on_failure': False,
}

def extract_task(**context):
    raw = extract_all()
    # Push to Xcom so the next task can read it
    context['ti'].xcom_push(key='raw_data', value = raw)

def transform_task(**context):
    raw = context['ti'].xcom_pull(key='raw_data', task_ids='extract')
    transformed = transform_all(raw)
    context['ti'].xcom_push(key='transformed_data', value=transformed)

def load_task(**context):
    transformed = context['ti'].xcom_pull(key='transformed_data', task_ids='transform')
    load_all(transformed)

with DAG(
    dag_id='ecommerce_etl',
    default_args=default_args,
    description='E-commerce ETL pipeline',
    schedule_interval='0 6 * * *',  # 6am daily
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=['etl', 'ecommerce'],
) as dag:

    extract = PythonOperator(task_id='extract', python_callable=extract_task)
    transform = PythonOperator(task_id='transform', python_callable=transform_task)
    load = PythonOperator(task_id='load', python_callable=load_task)

    extract >> transform >> load  # defines the dependency order
