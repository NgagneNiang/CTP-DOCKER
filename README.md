# Plateforme DataOps Docker - CTP Master 1 IABD
## UCAD / École Supérieure Polytechnique - 2025-2026

---

## Structure du projet

```
ctp-docker/
├── dockerfiles/
│   ├── spark/          # Apache Spark 3.5.0 (master + worker)
│   ├── tensorflow/     # TensorFlow 2.13 + Keras
│   ├── hadoop/         # Hadoop HDFS 3.3.6 (namenode + datanode)
│   ├── airflow/        # Apache Airflow 2.7.3 + DAG DataOps
│   └── jupyter/        # Jupyter Notebook + PySpark + TF
├── compose/
│   └── docker-compose.yml   # Orchestration complète (11 services)
├── swarm/
│   └── docker-stack.yml     # Déploiement Docker Swarm
├── scenario/
│   └── spark_traitement_meteo.py  # Job Spark du scénario métier
├── deploy.sh            # Script de déploiement automatisé
└── README.md
```

---

## Démarrage rapide

### Prérequis
- Docker >= 24.0
- Docker Compose >= 2.0
- RAM : 8 Go minimum recommandé

### Déploiement Docker Compose
```bash
chmod +x deploy.sh
./deploy.sh up
```

### Déploiement Docker Swarm
```bash
./deploy.sh swarm
./deploy.sh scale 5    # 5 workers Spark
```

### Tests de validation
```bash
./deploy.sh test
```

---

## URLs d'accès

| Service          | URL                          | Identifiants      |
|------------------|------------------------------|-------------------|
| Spark UI         | http://localhost:8080        | —                 |
| Jupyter Notebook | http://localhost:8888        | token: iabd2026   |
| Airflow          | http://localhost:8082        | admin / admin     |
| HDFS NameNode    | http://localhost:9870        | —                 |

---

## Scénario métier

Pipeline DataOps : **Prédiction météo Sénégal**

1. **Ingestion** → données météo 5 villes sénégalaises
2. **Validation** → nettoyage et contrôle qualité
3. **Stockage** → HDFS (réplication x2)
4. **Traitement** → Spark MLlib (régression)
5. **Visualisation** → Jupyter + TensorFlow/Keras

Orchestration : **Apache Airflow** (DAG `dataops_meteo_senegal`)

---

## Arrêt de la plateforme
```bash
./deploy.sh down
```
