#!/bin/bash

# PlantPulse Backend Startup Script
# This script ensures the backend keeps running even after SSH disconnection

set -e  # Exit on any error

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"
PID_FILE="$SCRIPT_DIR/backend.pid"
LOG_FILE="$LOG_DIR/backend.log"
ERROR_LOG="$LOG_DIR/backend_error.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Create logs directory
mkdir -p "$LOG_DIR"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} ✅ $1"
}

print_warning() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} ⚠️  $1"
}

print_error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} ❌ $1"
}

# Function to check if backend is running
is_running() {
    if [ -f "$PID_FILE" ]; then
        local pid=$(cat "$PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            rm -f "$PID_FILE"
            return 1
        fi
    fi
    return 1
}

# Function to stop the backend
stop_backend() {
    if is_running; then
        local pid=$(cat "$PID_FILE")
        print_status "Stopping backend (PID: $pid)..."
        
        # Try graceful shutdown first
        kill -TERM "$pid" 2>/dev/null || true
        
        # Wait up to 10 seconds for graceful shutdown
        for i in {1..10}; do
            if ! ps -p "$pid" > /dev/null 2>&1; then
                break
            fi
            sleep 1
        done
        
        # Force kill if still running
        if ps -p "$pid" > /dev/null 2>&1; then
            print_warning "Forcing shutdown..."
            kill -KILL "$pid" 2>/dev/null || true
        fi
        
        rm -f "$PID_FILE"
        print_success "Backend stopped"
    else
        print_warning "Backend is not running"
    fi
}

# Function to start the backend
start_backend() {
    if is_running; then
        print_warning "Backend is already running (PID: $(cat "$PID_FILE"))"
        return 0
    fi
    
    print_status "Starting PlantPulse Backend..."
    
    # Check if Docker is available and running
    if command -v docker &> /dev/null && docker info &> /dev/null; then
        print_status "Using Docker Compose..."
        
        # Start with Docker Compose in detached mode
        cd "$SCRIPT_DIR"
        docker-compose up -d --build
        
        # Get the container ID and save as PID
        local container_id=$(docker-compose ps -q api)
        if [ -n "$container_id" ]; then
            echo "$container_id" > "$PID_FILE"
            print_success "Backend started with Docker (Container: $container_id)"
        else
            print_error "Failed to start Docker container"
            return 1
        fi
        
    else
        print_status "Docker not available, using Python directly..."
        
        # Check if Python virtual environment exists
        if [ -d "$SCRIPT_DIR/venv" ]; then
            source "$SCRIPT_DIR/venv/bin/activate"
        elif [ -d "$SCRIPT_DIR/.venv" ]; then
            source "$SCRIPT_DIR/.venv/bin/activate"
        fi
        
        # Start the backend using uvicorn
        cd "$SCRIPT_DIR"
        nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload \
            > "$LOG_FILE" 2> "$ERROR_LOG" &
        
        local pid=$!
        echo "$pid" > "$PID_FILE"
        
        # Wait a moment to check if it started successfully
        sleep 2
        if ps -p "$pid" > /dev/null 2>&1; then
            print_success "Backend started (PID: $pid)"
        else
            print_error "Failed to start backend"
            rm -f "$PID_FILE"
            return 1
        fi
    fi
    
    # Wait for backend to be ready
    print_status "Waiting for backend to be ready..."
    for i in {1..30}; do
        if curl -s http://localhost:8000/docs > /dev/null 2>&1; then
                print_success "Backend is ready! 🚀"
    print_status "API Documentation: http://$(hostname -I | awk '{print $1}'):8000/docs"
    
    # Start ngrok if requested
    if [ "${START_NGROK:-false}" = "true" ]; then
        print_status "Starting ngrok tunnel..."
        "$SCRIPT_DIR/start_ngrok.sh" start
    fi
    
    return 0
        fi
        sleep 2
    done
    
    print_warning "Backend started but health check failed"
    return 0
}

# Function to restart the backend
restart_backend() {
    print_status "Restarting backend..."
    stop_backend
    sleep 2
    start_backend
}

# Function to show status
show_status() {
    if is_running; then
        local pid=$(cat "$PID_FILE")
        print_success "Backend is running (PID: $pid)"
        
        # Show resource usage if available
        if ps -p "$pid" -o pid,ppid,cmd,%mem,%cpu --no-headers 2>/dev/null; then
            echo ""
        fi
        
        # Check if API is responding
        if curl -s http://localhost:8000/docs > /dev/null 2>&1; then
            print_success "API is responding ✅"
        else
            print_warning "Process running but API not responding ⚠️"
        fi
    else
        print_error "Backend is not running ❌"
        return 1
    fi
}

# Function to show logs
show_logs() {
    local lines=${1:-50}
    
    if [ -f "$LOG_FILE" ]; then
        print_status "Showing last $lines lines of logs:"
        tail -n "$lines" "$LOG_FILE"
    fi
    
    if [ -f "$ERROR_LOG" ] && [ -s "$ERROR_LOG" ]; then
        print_warning "Recent errors:"
        tail -n "$lines" "$ERROR_LOG"
    fi
    
    # If using Docker, also show Docker logs
    if [ -f "$PID_FILE" ] && command -v docker &> /dev/null; then
        local container_id=$(cat "$PID_FILE")
        if docker ps -q --no-trunc | grep -q "$container_id"; then
            print_status "Docker logs:"
            docker logs --tail "$lines" "$container_id"
        fi
    fi
}

# Function to run in daemon mode (keeps restarting on failure)
run_daemon() {
    print_status "Starting in daemon mode (auto-restart on failure)..."
    
    while true; do
        if ! is_running; then
            print_warning "Backend not running, attempting to start..."
            start_backend
        fi
        
        sleep 30  # Check every 30 seconds
    done
}

# Main script logic
case "${1:-start}" in
    start)
        start_backend
        ;;
    stop)
        stop_backend
        ;;
    restart)
        restart_backend
        ;;
    status)
        show_status
        ;;
    logs)
        show_logs "${2:-50}"
        ;;
    daemon)
        run_daemon
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs [lines]|daemon}"
        echo ""
        echo "Commands:"
        echo "  start   - Start the backend"
        echo "  stop    - Stop the backend"
        echo "  restart - Restart the backend"
        echo "  status  - Show backend status"
        echo "  logs    - Show recent logs (default: 50 lines)"
        echo "  daemon  - Run in daemon mode (auto-restart on failure)"
        echo ""
        echo "Examples:"
        echo "  $0 start                 # Start the backend"
        echo "  $0 logs 100             # Show last 100 log lines"
        echo "  nohup $0 daemon &       # Run daemon in background"
        exit 1
        ;;
esac
