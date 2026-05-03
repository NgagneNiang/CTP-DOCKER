# ============================================================
# Dockerfile - Jupyter Notebook
# CTP Master 1 IABD - UCAD/ESP
# ============================================================
FROM jupyter/scipy-notebook:python-3.10

LABEL maintainer="M1-IABD-UCAD"
LABEL description="Jupyter Notebook avec PySpark, TensorFlow et outils DataOps"

USER root

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    curl \
    wget \
    graphviz \
    && rm -rf /var/lib/apt/lists/*

USER ${NB_UID}

# Installation des bibliothèques Python
RUN pip install --no-cache-dir \
    pyspark==3.5.0 \
    tensorflow==2.13.0 \
    keras==2.13.1 \
    scikit-learn==1.3.0 \
    matplotlib==3.7.2 \
    seaborn==0.12.2 \
    plotly==5.17.0 \
    pandas==2.0.3 \
    numpy==1.24.3 \
    pyarrow==13.0.0 \
    hdfs==2.7.3 \
    requests==2.31.0 \
    jupyterlab-git \
    nbformat

# Variables d'environnement
ENV SPARK_MASTER=spark://spark-master:7077
ENV JUPYTER_ENABLE_LAB=yes
ENV JUPYTER_TOKEN=iabd2026

# Copie des notebooks
COPY notebooks/ /home/jovyan/work/

# Répertoires de données
RUN mkdir -p /home/jovyan/work/data /home/jovyan/work/models

EXPOSE 8888

CMD ["start-notebook.sh", "--NotebookApp.token=${JUPYTER_TOKEN}", \
     "--NotebookApp.notebook_dir=/home/jovyan/work"]
