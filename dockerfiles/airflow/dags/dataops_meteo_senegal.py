"""
DAG DataOps - Pipeline Météo Sénégal
Scénario métier : Ingestion, stockage HDFS, traitement Spark, 
                  prédiction ML et visualisation Jupyter.

CTP Master 1 IABD - UCAD/ESP
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.apache.spark.operators.spark_submit import SparkSubmitOperator

# ── Paramètres par défaut ──────────────────────────────────
default_args = {
    'owner': 'M1-IABD',
    'depends_on_past': False,
    'start_date': datetime(2026, 1, 1),
    'email_on_failure': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# ── Fonctions Python ───────────────────────────────────────
def ingestion_donnees_meteo(**kwargs):
    """
    Étape 1 : Ingestion des données météo (simulation CSV).
    En production : appel API OpenWeatherMap ou données ANACIM.
    """
    import pandas as pd
    import numpy as np
    import os

    np.random.seed(42)
    n = 500
    villes = ['Dakar', 'Thiès', 'Saint-Louis', 'Ziguinchor', 'Kaolack']

    df = pd.DataFrame({
        'date': pd.date_range('2025-01-01', periods=n, freq='D').repeat(1)[:n],
        'ville': np.random.choice(villes, n),
        'temperature': np.round(np.random.uniform(20, 42, n), 1),
        'humidite': np.round(np.random.uniform(30, 95, n), 1),
        'precipitation': np.round(np.random.exponential(2, n), 2),
        'vent_kmh': np.round(np.random.uniform(5, 40, n), 1),
    })

    output_path = '/data/raw/meteo_senegal.csv'
    os.makedirs('/data/raw', exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"[OK] {len(df)} enregistrements ingérés -> {output_path}")
    return output_path


def validation_donnees(**kwargs):
    """Étape 2 : Validation et nettoyage des données."""
    import pandas as pd

    df = pd.read_csv('/data/raw/meteo_senegal.csv')
    print(f"[INFO] Lignes avant nettoyage : {len(df)}")

    # Suppression des valeurs aberrantes
    df = df[df['temperature'].between(15, 50)]
    df = df[df['humidite'].between(0, 100)]
    df = df.dropna()

    df.to_csv('/data/validated/meteo_clean.csv', index=False)
    import os
    os.makedirs('/data/validated', exist_ok=True)
    df.to_csv('/data/validated/meteo_clean.csv', index=False)
    print(f"[OK] Données validées : {len(df)} lignes -> /data/validated/meteo_clean.csv")


def generer_rapport_qualite(**kwargs):
    """Étape 5 : Génération du rapport de qualité."""
    import pandas as pd
    import json
    import os

    df = pd.read_csv('/data/validated/meteo_clean.csv')
    rapport = {
        'total_lignes': len(df),
        'villes': df['ville'].nunique(),
        'temperature_moy': round(df['temperature'].mean(), 2),
        'humidite_moy': round(df['humidite'].mean(), 2),
        'date_generation': datetime.now().isoformat(),
    }

    os.makedirs('/data/rapports', exist_ok=True)
    with open('/data/rapports/qualite.json', 'w') as f:
        json.dump(rapport, f, indent=2)
    print(f"[OK] Rapport qualité généré : {rapport}")


# ── Définition du DAG ──────────────────────────────────────
with DAG(
    dag_id='dataops_meteo_senegal',
    default_args=default_args,
    description='Pipeline DataOps - Données Météo Sénégal',
    schedule_interval='@daily',
    catchup=False,
    tags=['dataops', 'meteo', 'spark', 'iabd'],
) as dag:

    t1_ingestion = PythonOperator(
        task_id='ingestion_donnees_meteo',
        python_callable=ingestion_donnees_meteo,
    )

    t2_validation = PythonOperator(
        task_id='validation_donnees',
        python_callable=validation_donnees,
    )

    t3_hdfs_upload = BashOperator(
        task_id='upload_hdfs',
        bash_command="""
            hdfs dfs -mkdir -p /data/meteo/raw /data/meteo/validated 2>/dev/null || true
            hdfs dfs -put -f /data/validated/meteo_clean.csv /data/meteo/validated/ 2>/dev/null || \
            echo '[WARN] HDFS non disponible, fichier conservé localement'
        """,
    )

    t4_spark_traitement = SparkSubmitOperator(
        task_id='traitement_spark',
        application='/opt/airflow/dags/../scripts/spark_traitement_meteo.py',
        conn_id='spark_default',
        executor_memory='1g',
        driver_memory='512m',
        name='traitement_meteo_senegal',
        verbose=False,
    )

    t5_rapport = PythonOperator(
        task_id='generer_rapport_qualite',
        python_callable=generer_rapport_qualite,
    )

    # Dépendances
    t1_ingestion >> t2_validation >> t3_hdfs_upload >> t4_spark_traitement >> t5_rapport
