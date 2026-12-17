FROM apache/airflow:3.4.1-python3.12
RUN pip install --no-cache-dir "apache-airflow==3.4.1"     apache-airflow-providers-standard apache-airflow-providers-google     apache-airflow-providers-http     apache-airflow-providers-postgres     --constraint https://raw.githubusercontent.com/apache/airflow/constraints-3.4.1/constraints-3.12.txt
