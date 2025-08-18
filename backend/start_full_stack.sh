#!/bin/bash

# PlantPulse Full Stack Startup Script
# Starts backend + ngrok tunnel + monitoring in one command

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "\n${BLUE}================================${NC}"
    echo -e "${BLUE} PlantPulse Full Stack Startup${NC}"
    echo -e "${BLUE}================================${NC}\n"
}

print_step() {
    echo -e "${GREEN}[STEP]${NC} $1"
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

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

# Function to start everything
start_full_stack() {
    print_header
    
    # Step 1: Start Backend
    print_step "Starting PlantPulse Backend..."
    if "$SCRIPT_DIR/start_backend.sh" start; then
        print_success "Backend started ✅"
    else
        print_error "Failed to start backend ❌"
        return 1
    fi
    
    # Wait a moment for backend to stabilize
    sleep 3
    
    # Step 2: Start Ngrok Tunnel
    print_step "Starting Ngrok Tunnel..."
    if "$SCRIPT_DIR/start_ngrok.sh" start; then
        print_success "Ngrok tunnel started ✅"
        
        # Get the public URL
        local ngrok_url
        if ngrok_url=$("$SCRIPT_DIR/start_ngrok.sh" url); then
            print_success "Public URL: $ngrok_url"
            
            # Save URL for easy access
            echo "$ngrok_url" > "$SCRIPT_DIR/public_url.txt"
            
            # Show embedded device configuration
            echo ""
            print_info "📱 Embedded Device Configuration:"
            echo -e "   ${GREEN}Sensor Data URL: $ngrok_url/v1/api/sensor-data${NC}"
            echo -e "   ${GREEN}Trigger Watering: $ngrok_url/v1/api/plants/{id}/trigger-watering${NC}"
            echo ""
        fi
    else
        print_warning "Ngrok tunnel failed (continuing without tunnel) ⚠️"
    fi
    
    # Step 3: Start Monitoring (optional)
    if [ "${START_MONITORING:-true}" = "true" ]; then
        print_step "Starting Health Monitoring..."
        nohup "$SCRIPT_DIR/monitor_backend.sh" monitor > "$LOG_DIR/monitor_daemon.log" 2>&1 &
        echo $! > "$SCRIPT_DIR/monitor.pid"
        print_success "Monitoring started in background ✅"
    fi
    
    # Step 4: Show Status Summary
    echo ""
    print_step "System Status Summary:"
    echo ""
    
    # Backend status
    if "$SCRIPT_DIR/start_backend.sh" status > /dev/null 2>&1; then
        print_success "Backend: RUNNING ✅"
    else
        print_error "Backend: NOT RUNNING ❌"
    fi
    
    # Ngrok status
    if "$SCRIPT_DIR/start_ngrok.sh" status > /dev/null 2>&1; then
        print_success "Ngrok: RUNNING ✅"
    else
        print_warning "Ngrok: NOT RUNNING ⚠️"
    fi
    
    # Monitoring status
    if [ -f "$SCRIPT_DIR/monitor.pid" ] && ps -p $(cat "$SCRIPT_DIR/monitor.pid") > /dev/null 2>&1; then
        print_success "Monitoring: RUNNING ✅"
    else
        print_warning "Monitoring: NOT RUNNING ⚠️"
    fi
    
    echo ""
    print_info "🌐 Access Points:"
    
    # Local access
    local local_ip=$(hostname -I | awk '{print $1}' 2>/dev/null || echo "localhost")
    echo -e "   ${BLUE}Local API:${NC} http://$local_ip:8000"
    echo -e "   ${BLUE}Local Docs:${NC} http://$local_ip:8000/docs"
    
    # Public access (if ngrok is running)
    if [ -f "$SCRIPT_DIR/public_url.txt" ]; then
        local public_url=$(cat "$SCRIPT_DIR/public_url.txt")
        echo -e "   ${GREEN}Public API:${NC} $public_url"
        echo -e "   ${GREEN}Public Docs:${NC} $public_url/docs"
    fi
    
    # Ngrok dashboard
    echo -e "   ${YELLOW}Ngrok Dashboard:${NC} http://localhost:4040"
    
    echo ""
    print_info "📋 Management Commands:"
    echo -e "   ${BLUE}Check Status:${NC} $SCRIPT_DIR/start_full_stack.sh status"
    echo -e "   ${BLUE}Stop All:${NC} $SCRIPT_DIR/start_full_stack.sh stop"
    echo -e "   ${BLUE}Restart All:${NC} $SCRIPT_DIR/start_full_stack.sh restart"
    echo -e "   ${BLUE}View Logs:${NC} $SCRIPT_DIR/start_full_stack.sh logs"
    
    echo ""
    print_success "PlantPulse Full Stack is now running! 🚀🌱"
}

# Function to stop everything
stop_full_stack() {
    print_step "Stopping PlantPulse Full Stack..."
    
    # Stop monitoring
    if [ -f "$SCRIPT_DIR/monitor.pid" ]; then
        local monitor_pid=$(cat "$SCRIPT_DIR/monitor.pid")
        if ps -p "$monitor_pid" > /dev/null 2>&1; then
            kill -TERM "$monitor_pid" 2>/dev/null || true
            rm -f "$SCRIPT_DIR/monitor.pid"
            print_success "Monitoring stopped ✅"
        fi
    fi
    
    # Stop ngrok
    if "$SCRIPT_DIR/start_ngrok.sh" stop; then
        print_success "Ngrok stopped ✅"
    fi
    
    # Stop backend
    if "$SCRIPT_DIR/start_backend.sh" stop; then
        print_success "Backend stopped ✅"
    fi
    
    # Clean up
    rm -f "$SCRIPT_DIR/public_url.txt"
    
    print_success "All services stopped ✅"
}

# Function to restart everything
restart_full_stack() {
    print_step "Restarting PlantPulse Full Stack..."
    stop_full_stack
    sleep 3
    start_full_stack
}

# Function to show status
show_full_status() {
    print_header
    
    echo -e "${BLUE}Backend Status:${NC}"
    "$SCRIPT_DIR/start_backend.sh" status || true
    echo ""
    
    echo -e "${BLUE}Ngrok Status:${NC}"
    "$SCRIPT_DIR/start_ngrok.sh" status || true
    echo ""
    
    echo -e "${BLUE}Monitoring Status:${NC}"
    if [ -f "$SCRIPT_DIR/monitor.pid" ] && ps -p $(cat "$SCRIPT_DIR/monitor.pid") > /dev/null 2>&1; then
        print_success "Health monitoring is running (PID: $(cat "$SCRIPT_DIR/monitor.pid")) ✅"
    else
        print_warning "Health monitoring is not running ⚠️"
    fi
    echo ""
    
    # Show public URL if available
    if [ -f "$SCRIPT_DIR/public_url.txt" ]; then
        local public_url=$(cat "$SCRIPT_DIR/public_url.txt")
        echo -e "${GREEN}🌐 Public URL: $public_url${NC}"
        echo -e "${GREEN}📱 Sensor Data: $public_url/v1/api/sensor-data${NC}"
        echo ""
    fi
    
    # Quick health check
    print_info "Performing quick health check..."
    if "$SCRIPT_DIR/monitor_backend.sh" check > /dev/null 2>&1; then
        print_success "System health: GOOD ✅"
    else
        print_warning "System health: ISSUES DETECTED ⚠️"
        print_info "Run '$SCRIPT_DIR/monitor_backend.sh check' for details"
    fi
}

# Function to show logs
show_all_logs() {
    local lines=${1:-50}
    
    echo -e "${BLUE}=== Backend Logs ===${NC}"
    "$SCRIPT_DIR/start_backend.sh" logs "$lines"
    echo ""
    
    echo -e "${BLUE}=== Ngrok Logs ===${NC}"
    "$SCRIPT_DIR/start_ngrok.sh" logs "$lines"
    echo ""
    
    echo -e "${BLUE}=== Monitor Logs ===${NC}"
    "$SCRIPT_DIR/monitor_backend.sh" logs "$lines"
    echo ""
}

# Function to run in daemon mode
run_daemon() {
    print_step "Starting PlantPulse Full Stack in daemon mode..."
    
    # Start everything
    start_full_stack
    
    # Keep monitoring and restarting if needed
    while true; do
        sleep 60  # Check every minute
        
        # Check if backend is running
        if ! "$SCRIPT_DIR/start_backend.sh" status > /dev/null 2>&1; then
            print_warning "Backend down, restarting..."
            "$SCRIPT_DIR/start_backend.sh" start
        fi
        
        # Check if ngrok is running
        if ! "$SCRIPT_DIR/start_ngrok.sh" status > /dev/null 2>&1; then
            print_warning "Ngrok down, restarting..."
            "$SCRIPT_DIR/start_ngrok.sh" start
        fi
        
        # Check if monitoring is running
        if [ "${START_MONITORING:-true}" = "true" ] && ([ ! -f "$SCRIPT_DIR/monitor.pid" ] || ! ps -p $(cat "$SCRIPT_DIR/monitor.pid") > /dev/null 2>&1); then
            print_warning "Monitoring down, restarting..."
            nohup "$SCRIPT_DIR/monitor_backend.sh" monitor > "$LOG_DIR/monitor_daemon.log" 2>&1 &
            echo $! > "$SCRIPT_DIR/monitor.pid"
        fi
    done
}

# Main script
case "${1:-start}" in
    start)
        start_full_stack
        ;;
    stop)
        stop_full_stack
        ;;
    restart)
        restart_full_stack
        ;;
    status)
        show_full_status
        ;;
    logs)
        show_all_logs "${2:-50}"
        ;;
    daemon)
        run_daemon
        ;;
    url)
        if [ -f "$SCRIPT_DIR/public_url.txt" ]; then
            cat "$SCRIPT_DIR/public_url.txt"
        else
            print_error "No public URL available (ngrok not running?)"
            exit 1
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs [lines]|daemon|url}"
        echo ""
        echo "Commands:"
        echo "  start    - Start backend + ngrok + monitoring"
        echo "  stop     - Stop all services"
        echo "  restart  - Restart all services"
        echo "  status   - Show status of all services"
        echo "  logs     - Show logs from all services"
        echo "  daemon   - Run in daemon mode (auto-restart)"
        echo "  url      - Get current public URL"
        echo ""
        echo "Examples:"
        echo "  $0 start                    # Start everything"
        echo "  $0 status                   # Check all services"
        echo "  nohup $0 daemon &           # Run daemon in background"
        echo "  URL=\$($0 url)              # Get public URL"
        echo ""
        echo "Environment Variables:"
        echo "  START_MONITORING=false      # Skip monitoring startup"
        exit 1
        ;;
esac
