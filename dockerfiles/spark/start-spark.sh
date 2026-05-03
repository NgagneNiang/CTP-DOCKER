#!/bin/bash
# Script de démarrage Spark (Master ou Worker)

if [ "$SPARK_MODE" = "master" ]; then
    echo ">>> Démarrage du Spark Master..."
    exec ${SPARK_HOME}/bin/spark-class org.apache.spark.deploy.master.Master \
        --host ${SPARK_MASTER_HOST:-spark-master} \
        --port ${SPARK_MASTER_PORT:-7077} \
        --webui-port ${SPARK_MASTER_WEBUI_PORT:-8080}
elif [ "$SPARK_MODE" = "worker" ]; then
    echo ">>> Démarrage du Spark Worker..."
    exec ${SPARK_HOME}/bin/spark-class org.apache.spark.deploy.worker.Worker \
        spark://${SPARK_MASTER_HOST:-spark-master}:${SPARK_MASTER_PORT:-7077} \
        --webui-port ${SPARK_WORKER_WEBUI_PORT:-8081}
else
    echo "Erreur: SPARK_MODE doit être 'master' ou 'worker'"
    exit 1
fi
