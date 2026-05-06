#!/bin/bash

set -e

echo "=========================================="
echo "  AegisMTD Deployment Script"
echo "=========================================="
echo ""

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_docker() {
    print_status "Checking Docker installation..."

    if ! command -v docker >/dev/null 2>&1; then
        print_error "Docker is not installed."
        exit 1
    fi

    if command -v docker-compose >/dev/null 2>&1; then
        COMPOSE_CMD="docker-compose"
    elif docker compose version >/dev/null 2>&1; then
        COMPOSE_CMD="docker compose"
    else
        print_error "Docker Compose is not installed."
        exit 1
    fi

    print_success "Docker and Compose are available"
}

check_ports() {
    print_status "Checking common service ports..."

    for port in 80 5000 8080 2222; do
        if command -v lsof >/dev/null 2>&1 && lsof -Pi :"$port" -sTCP:LISTEN -t >/dev/null 2>&1; then
            print_warning "Port $port is already in use"
        fi
    done
}

create_directories() {
    print_status "Ensuring runtime directories exist..."
    mkdir -p data logs reports
    print_success "Directories ready"
}

build_images() {
    print_status "Building containers..."
    $COMPOSE_CMD build --no-cache
    print_success "Containers built"
}

start_services() {
    print_status "Starting services..."
    $COMPOSE_CMD up -d
    print_success "Services started"
}

wait_for_services() {
    print_status "Waiting for backend API..."
    timeout=90
    while [ $timeout -gt 0 ]; do
        if curl -fsS http://127.0.0.1:5000/api/health >/dev/null 2>&1; then
            print_success "Backend API is healthy"
            break
        fi
        sleep 3
        timeout=$((timeout - 3))
    done

    if [ $timeout -le 0 ]; then
        print_error "Backend API did not become healthy in time"
        exit 1
    fi

    print_status "Waiting for frontend..."
    timeout=60
    while [ $timeout -gt 0 ]; do
        if curl -fsS http://127.0.0.1/ >/dev/null 2>&1; then
            print_success "Frontend is responding"
            break
        fi
        sleep 3
        timeout=$((timeout - 3))
    done

    if [ $timeout -le 0 ]; then
        print_warning "Frontend did not respond on port 80 yet"
    fi
}

show_status() {
    print_status "Service status:"
    echo ""
    $COMPOSE_CMD ps
    echo ""
}

show_access_info() {
    echo ""
    echo "=========================================="
    echo "  AegisMTD Platform Ready"
    echo "=========================================="
    echo ""
    echo "Local access:"
    echo "  Dashboard:    http://127.0.0.1"
    echo "  Login:        http://127.0.0.1/login.html"
    echo "  API Status:   http://127.0.0.1:5000/api/status"
    echo ""
    echo "Containers:"
    echo "  backend       aegis-backend"
    echo "  frontend      aegis-frontend"
    echo "  honeypot-web  honeypot-web"
    echo "  honeypot-ssh  honeypot-ssh (optional)"
    echo ""
    echo "Management:"
    echo "  Logs:         $COMPOSE_CMD logs -f"
    echo "  Stop:         $COMPOSE_CMD down"
    echo "  Restart:      $COMPOSE_CMD restart"
    echo ""
    echo "Accounts:"
    echo "  admin / admin@123"
    echo "  viewer / viewer@123"
    echo ""
}

main() {
    check_docker
    check_ports
    create_directories
    build_images
    start_services
    wait_for_services
    show_status
    show_access_info
    print_success "Deployment completed successfully"
}

case "${1:-deploy}" in
    deploy)
        main
        ;;
    start)
        check_docker
        $COMPOSE_CMD up -d
        show_access_info
        ;;
    stop)
        check_docker
        $COMPOSE_CMD down
        print_success "Services stopped"
        ;;
    restart)
        check_docker
        $COMPOSE_CMD restart
        print_success "Services restarted"
        ;;
    status)
        check_docker
        show_status
        ;;
    logs)
        check_docker
        $COMPOSE_CMD logs -f
        ;;
    clean)
        check_docker
        print_warning "This will remove containers, images, and named volumes."
        read -p "Continue? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            $COMPOSE_CMD down -v --rmi all
            print_success "Docker cleanup completed"
        fi
        ;;
    help)
        echo "Usage: $0 [deploy|start|stop|restart|status|logs|clean|help]"
        ;;
    *)
        print_error "Unknown command: $1"
        exit 1
        ;;
esac
