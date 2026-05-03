# ============================================================
# Dockerfile - Apache Airflow
# CTP Master 1 IABD - UCAD/ESP
# ============================================================
FROM apache/airflow:2.7.3-python3.10

LABEL maintainer="M1-IABD-UCAD"
LABEL description="Apache Airflow 2.7.3 - Orchestration des workflows DataOps"

USER root

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    wget \
    && rm -rf /var/lib/apt/lists/*

USER airflow

# Variables d'environnement Airflow
ENV AIRFLOW_HOME=/opt/airflow
ENV AIRFLOW__CORE__EXECUTOR=LocalExecutor
ENV AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@postgres:5432/airflow
ENV AIRFLOW__CORE__FERNET_KEY=ZmDfcTF7_60GrrY167zsiPd67pEvs0aGOv2oasOM1Pg=
ENV AIRFLOW__CORE__LOAD_EXAMPLES=False
ENV AIRFLOW__WEBSERVER__EXPOSE_CONFIG=True

# Installation des providers et bibliothèques
RUN pip install --no-cache-dir \
    apache-airflow-providers-apache-spark==4.1.5 \
    apache-airflow-providers-apache-hdfs==4.1.1 \
    apache-airflow-providers-postgres==5.7.1 \
    apache-airflow-providers-http==4.5.2 \
    pandas==2.0.3 \
    requests==2.31.0

# Copie des DAGs (si présents)
COPY --chown=airflow:root dags/ ${AIRFLOW_HOME}/dags/

# Ports
EXPOSE 8080

CMD ["webserver"]
