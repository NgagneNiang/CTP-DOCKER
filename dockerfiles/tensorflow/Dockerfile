# ============================================================
# Dockerfile - TensorFlow / Keras
# CTP Master 1 IABD - UCAD/ESP
# ============================================================
FROM python:3.10-slim

LABEL maintainer="M1-IABD-UCAD"
LABEL description="TensorFlow 2.13 + Keras - Environnement IA standardisé"

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV TF_CPP_MIN_LOG_LEVEL=2
ENV WORKDIR=/app

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    build-essential \
    libhdf5-dev \
    libssl-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Création du répertoire de travail
RUN mkdir -p ${WORKDIR}/models ${WORKDIR}/data ${WORKDIR}/outputs

WORKDIR ${WORKDIR}

# Installation des bibliothèques Python IA
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie des scripts de validation
COPY validate_tf.py .

# Port pour le serveur TensorFlow Serving (si utilisé)
EXPOSE 8501 8500

CMD ["python3", "validate_tf.py"]
