#!/bin/bash
# ============================================================
# deploy.sh - Script de déploiement complet
# CTP Master 1 IABD - UCAD/ESP 2025-2026
# ============================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info()    { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[OK]${NC}   $1"; }
log_warn()    { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error()   { echo -e "${RED}[ERR]${NC}  $1"; exit 1; }

banner() {
    echo ""
    echo -e "${BLUE}╔══════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  Plateforme DataOps Docker - IABD UCAD/ESP  ║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════╝${NC}"
    echo ""
}

# ── Vérifications préliminaires ───────────────────────────
check_deps() {
    log_info "Vérification des dépendances..."
    command -v docker >/dev/null 2>&1 || log_error "Docker n'est pas installé"
    command -v docker-compose >/dev/null 2>&1 || \
        docker compose version >/dev/null 2>&1 || \
        log_error "Docker Compose n'est pas installé"
    log_success "Dépendances OK"
}

# ── Construction des images ───────────────────────────────
build_images() {
    log_info "Construction des images Docker..."
    cd compose/
    docker compose -f docker-compose.yml build --no-cache
    log_success "Images construites"
    cd ..
}

# ── Déploiement Docker Compose ────────────────────────────
deploy_compose() {
    log_info "Déploiement avec Docker Compose..."
    cd compose/
    docker compose -f docker-compose.yml up -d
    log_success "Services démarrés"
    cd ..

    echo ""
    log_info "URLs d'accès :"
    echo "  - Spark UI      : http://localhost:8080"
    echo "  - Jupyter       : http://localhost:8888 (token: iabd2026)"
    echo "  - Airflow       : http://localhost:8082 (admin/admin)"
    echo "  - HDFS NameNode : http://localhost:9870"
}

# ── Déploiement Docker Swarm ──────────────────────────────
deploy_swarm() {
    log_info "Initialisation du Swarm..."
    docker swarm init 2>/dev/null || log_warn "Swarm déjà initialisé"

    log_info "Déploiement de la stack Swarm..."
    docker stack deploy -c swarm/docker-stack.yml dataops-iabd
    log_success "Stack Swarm déployée"

    echo ""
    log_info "État des services :"
    sleep 5
    docker service ls
}

# ── Mise à l'échelle ──────────────────────────────────────
scale_workers() {
    NB=${1:-3}
    log_info "Mise à l'échelle des workers Spark -> $NB replicas..."
    docker service scale dataops-iabd_spark-worker=$NB
    log_success "Workers Spark : $NB replicas"
}

# ── Tests de validation ───────────────────────────────────
run_tests() {
    log_info "Tests de validation..."

    # Test Spark
    docker exec spark-master \
        ${SPARK_HOME:-/opt/spark}/bin/spark-submit \
        --master local[*] \
        /data/spark_traitement_meteo.py 2>/dev/null && \
        log_success "Spark : OK" || log_warn "Spark : test échoué (vérifier les logs)"

    # Test HDFS
    docker exec namenode \
        hdfs dfs -ls / 2>/dev/null && \
        log_success "HDFS : OK" || log_warn "HDFS : non disponible"

    # Test Airflow
    curl -s http://localhost:8082/health | grep -q "healthy" && \
        log_success "Airflow : OK" || log_warn "Airflow : non disponible"

    # Test Jupyter
    curl -s http://localhost:8888/api 2>/dev/null | grep -q "version" && \
        log_success "Jupyter : OK" || log_warn "Jupyter : non disponible"
}

# ── Arrêt ─────────────────────────────────────────────────
stop_all() {
    log_info "Arrêt de la plateforme..."
    cd compose/ && docker compose down -v 2>/dev/null || true; cd ..
    docker stack rm dataops-iabd 2>/dev/null || true
    log_success "Plateforme arrêtée"
}

# ── Main ──────────────────────────────────────────────────
banner
check_deps

case "${1:-help}" in
    build)         build_images ;;
    up|compose)    build_images && deploy_compose ;;
    swarm)         build_images && deploy_swarm ;;
    scale)         scale_workers $2 ;;
    test)          run_tests ;;
    down|stop)     stop_all ;;
    *)
        echo "Usage: $0 {build|up|swarm|scale [N]|test|down}"
        echo ""
        echo "  build  - Construire les images Docker"
        echo "  up     - Déployer avec Docker Compose"
        echo "  swarm  - Déployer avec Docker Swarm"
        echo "  scale N- Mettre à l'échelle les workers Spark"
        echo "  test   - Lancer les tests de validation"
        echo "  down   - Arrêter tous les services"
        ;;
esac
