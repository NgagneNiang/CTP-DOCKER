#!/bin/bash
set -e

if [ "$HADOOP_NODE" = "namenode" ]; then
    echo ">>> Formatage et démarrage du NameNode HDFS..."
    if [ ! -f /data/hdfs/namenode/current/VERSION ]; then
        ${HADOOP_HOME}/bin/hdfs namenode -format -force
    fi
    exec ${HADOOP_HOME}/bin/hdfs namenode
elif [ "$HADOOP_NODE" = "datanode" ]; then
    echo ">>> Démarrage du DataNode HDFS..."
    exec ${HADOOP_HOME}/bin/hdfs datanode
else
    echo "Erreur: HADOOP_NODE doit être 'namenode' ou 'datanode'"
    exit 1
fi
