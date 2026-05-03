# ============================================================
# Dockerfile - Apache Spark
# CTP Master 1 IABD - UCAD/ESP
# ============================================================
FROM eclipse-temurin:11-jdk-jammy

LABEL maintainer="M1-IABD-UCAD"
LABEL description="Apache Spark 3.5.0 avec Python 3.10"

# Variables d'environnement
ENV SPARK_VERSION=3.5.0
ENV HADOOP_VERSION=3
ENV SPARK_HOME=/opt/spark
ENV JAVA_HOME=/opt/java/openjdk
ENV PATH="${SPARK_HOME}/bin:${SPARK_HOME}/sbin:${PATH}"
ENV PYTHONPATH="${SPARK_HOME}/python:${SPARK_HOME}/python/lib/py4j-0.10.9.7-src.zip:${PYTHONPATH}"
ENV PYSPARK_PYTHON=python3
ENV SPARK_MASTER_PORT=7077
ENV SPARK_MASTER_WEBUI_PORT=8080

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    wget \
    curl \
    procps \
    && rm -rf /var/lib/apt/lists/*

# Téléchargement et installation de Spark
RUN wget -q "https://archive.apache.org/dist/spark/spark-${SPARK_VERSION}/spark-${SPARK_VERSION}-bin-hadoop${HADOOP_VERSION}.tgz" \
    -O /tmp/spark.tgz \
    && tar -xzf /tmp/spark.tgz -C /opt/ \
    && mv /opt/spark-${SPARK_VERSION}-bin-hadoop${HADOOP_VERSION} ${SPARK_HOME} \
    && rm /tmp/spark.tgz

# Installation des bibliothèques Python pour PySpark
RUN pip3 install --no-cache-dir \
    pyspark==${SPARK_VERSION} \
    pandas==2.1.0 \
    numpy==1.24.0 \
    pyarrow==13.0.0

# Création du répertoire de travail et des logs
RUN mkdir -p /opt/spark/logs /opt/spark/work /data/spark

# Copie des scripts de démarrage
COPY start-spark.sh /usr/local/bin/start-spark.sh
RUN chmod +x /usr/local/bin/start-spark.sh

WORKDIR ${SPARK_HOME}

# Ports exposés
EXPOSE 7077 8080 8081 4040

ENTRYPOINT ["/usr/local/bin/start-spark.sh"]
