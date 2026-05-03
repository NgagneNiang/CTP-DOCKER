# ============================================================
# Dockerfile - Hadoop HDFS
# CTP Master 1 IABD - UCAD/ESP
# ============================================================
FROM eclipse-temurin:11-jdk-jammy

LABEL maintainer="M1-IABD-UCAD"
LABEL description="Hadoop 3.3.6 - Stockage distribué HDFS"

ENV HADOOP_VERSION=3.3.6
ENV HADOOP_HOME=/opt/hadoop
ENV HADOOP_CONF_DIR=${HADOOP_HOME}/etc/hadoop
ENV PATH="${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${PATH}"
ENV JAVA_HOME=/opt/java/openjdk

# Installation des dépendances
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    ssh \
    rsync \
    && rm -rf /var/lib/apt/lists/*

# Configuration SSH (requis par Hadoop)
RUN ssh-keygen -t rsa -P '' -f ~/.ssh/id_rsa \
    && cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys \
    && chmod 600 ~/.ssh/authorized_keys

# Téléchargement et installation de Hadoop
RUN wget -q "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
    -O /tmp/hadoop.tar.gz \
    && tar -xzf /tmp/hadoop.tar.gz -C /opt/ \
    && mv /opt/hadoop-${HADOOP_VERSION} ${HADOOP_HOME} \
    && rm /tmp/hadoop.tar.gz

# Création des répertoires HDFS
RUN mkdir -p /data/hdfs/namenode \
             /data/hdfs/datanode \
             /data/hdfs/tmp \
             /opt/hadoop/logs

# Copie des fichiers de configuration
COPY conf/core-site.xml ${HADOOP_CONF_DIR}/core-site.xml
COPY conf/hdfs-site.xml ${HADOOP_CONF_DIR}/hdfs-site.xml
COPY conf/hadoop-env.sh ${HADOOP_CONF_DIR}/hadoop-env.sh
COPY start-hadoop.sh /usr/local/bin/start-hadoop.sh
RUN chmod +x /usr/local/bin/start-hadoop.sh

# Ports HDFS
EXPOSE 9870 9000 9864 9866

ENTRYPOINT ["/usr/local/bin/start-hadoop.sh"]
