#!/bin/bash

# PlantPulse Ngrok Tunnel Management Script
# Provides stable domain access for backend API

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"
NGROK_LOG="$LOG_DIR/ngrok.log"
NGROK_PID_FILE="$SCRIPT_DIR/ngrok.pid"
NGROK_URL_FILE="$SCRIPT_DIR/ngrok_url.txt"
LOCAL_PORT=8000
NGROK_CONFIG="$SCRIPT_DIR/ngrok.yml"

# Custom domain configuration (load from environment or .env file)
if [ -f "$SCRIPT_DIR/.env" ]; then
    source "$SCRIPT_DIR/.env"
fi

# Ngrok domain settings (customize these)
NGROK_DOMAIN="${NGROK_DOMAIN:-}"                    # Your custom domain (e.g., api.yourdomain.com)
NGROK_SUBDOMAIN="${NGROK_SUBDOMAIN:-}"              # Free subdomain (e.g., plantpulse-yourname)
NGROK_REGION="${NGROK_REGION:-}"                    # Optional: Ngrok region (us, eu, ap, au, sa, jp, in)

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Create logs directory
mkdir -p "$LOG_DIR"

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

# Function to check if ngrok is installed
check_ngrok_installed() {
    if ! command -v ngrok &> /dev/null; then
        print_error "ngrok is not installed!"
        echo ""
        echo "Install ngrok:"
        echo "1. Download from https://ngrok.com/download"
        echo "2. Or use package manager:"
        echo "   # Ubuntu/Debian"
        echo "   curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null"
        echo "   echo 'deb https://ngrok-agent.s3.amazonaws.com buster main' | sudo tee /etc/apt/sources.list.d/ngrok.list"
        echo "   sudo apt update && sudo apt install ngrok"
        echo ""
        echo "   # CentOS/RHEL"
        echo "   sudo yum install -y ngrok"
        echo ""
        echo "3. Get auth token from https://dashboard.ngrok.com/get-started/your-authtoken"
        echo "4. Run: ngrok config add-authtoken YOUR_TOKEN"
        return 1
    fi
    return 0
}

# Function to check if ngrok is running
is_ngrok_running() {
    if [ -f "$NGROK_PID_FILE" ]; then
        local pid=$(cat "$NGROK_PID_FILE")
        if ps -p "$pid" > /dev/null 2>&1; then
            return 0
        else
            rm -f "$NGROK_PID_FILE" "$NGROK_URL_FILE"
            return 1
        fi
    fi
    return 1
}

# Function to get ngrok URL
get_ngrok_url() {
    # Try to get URL from API
    local url
    for i in {1..10}; do
        if url=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | grep -o '"public_url":"https://[^"]*"' | head -1 | cut -d'"' -f4); then
            if [ -n "$url" ]; then
                echo "$url" > "$NGROK_URL_FILE"
                echo "$url"
                return 0
            fi
        fi
        sleep 1
    done
    
    # Fallback: try to read from saved file
    if [ -f "$NGROK_URL_FILE" ]; then
        cat "$NGROK_URL_FILE"
        return 0
    fi
    
    return 1
}

# Function to create ngrok config
create_ngrok_config() {
    if [ ! -f "$NGROK_CONFIG" ]; then
        print_status "Creating ngrok configuration..."
        
        # Build tunnel configuration based on domain settings
        local tunnel_config=""
        
        if [ -n "$NGROK_DOMAIN" ]; then
            # Custom domain (requires paid plan)
            print_status "Using custom domain: $NGROK_DOMAIN"
            tunnel_config="    hostname: $NGROK_DOMAIN"
        elif [ -n "$NGROK_SUBDOMAIN" ]; then
            # Free subdomain
            print_status "Using subdomain: $NGROK_SUBDOMAIN.ngrok.io"
            tunnel_config="    subdomain: $NGROK_SUBDOMAIN"
        else
            # Random ngrok URL
            print_status "Using random ngrok URL"
            tunnel_config="    # No custom domain - will use random URL"
        fi
        
        # Build the config with optional region
        local region_config=""
        if [ -n "$NGROK_REGION" ]; then
            region_config="region: $NGROK_REGION"
        fi
        
        cat > "$NGROK_CONFIG" << EOF
version: "2"
authtoken_from_env: true
log_level: info
log_format: logfmt
log: $NGROK_LOG
$region_config

tunnels:
  plantpulse:
    proto: http
    addr: $LOCAL_PORT
$tunnel_config
    inspect: true
    bind_tls: true
    host_header: localhost:$LOCAL_PORT
    schemes:
      - https
      - http
EOF
        print_success "Ngrok config created at $NGROK_CONFIG"
        
        if [ -n "$NGROK_DOMAIN" ]; then
            print_warning "Custom domain requires ngrok paid plan and DNS setup"
            print_status "Make sure your domain points to tunnel.us.ngrok.com"
        fi
    fi
}

# Function to start ngrok
start_ngrok() {
    if ! check_ngrok_installed; then
        return 1
    fi
    
    if is_ngrok_running; then
        print_warning "Ngrok is already running (PID: $(cat "$NGROK_PID_FILE"))"
        local url=$(get_ngrok_url)
        if [ -n "$url" ]; then
            print_success "Ngrok URL: $url"
        fi
        return 0
    fi
    
    print_status "Starting ngrok tunnel..."
    
    # Check if backend is running
    if ! curl -s http://localhost:$LOCAL_PORT/docs > /dev/null 2>&1; then
        print_warning "Backend doesn't seem to be running on port $LOCAL_PORT"
        print_status "Starting backend first..."
        "$SCRIPT_DIR/start_backend.sh" start
        sleep 5
    fi
    
    # Create config if needed
    create_ngrok_config
    
    # Start ngrok in background
    nohup ngrok start --config="$NGROK_CONFIG" plantpulse > /dev/null 2>&1 &
    local ngrok_pid=$!
    echo "$ngrok_pid" > "$NGROK_PID_FILE"
    
    # Wait for ngrok to initialize
    print_status "Waiting for ngrok to initialize..."
    sleep 3
    
    # Check if ngrok started successfully
    if ! ps -p "$ngrok_pid" > /dev/null 2>&1; then
        print_error "Failed to start ngrok"
        rm -f "$NGROK_PID_FILE"
        return 1
    fi
    
    # Get the public URL
    local url
    if url=$(get_ngrok_url); then
        print_success "Ngrok tunnel started successfully!"
        print_success "Public URL: $url"
        print_success "Local API: http://localhost:$LOCAL_PORT"
        print_success "Ngrok Dashboard: http://localhost:4040"
        
        # Save URL for embedded device configuration
        echo "$url" > "$NGROK_URL_FILE"
        
        # Show embedded device configuration
        echo ""
        print_status "📱 Embedded Device Configuration:"
        echo -e "   ${GREEN}Backend URL: $url/v1/api/sensor-data${NC}"
        echo -e "   ${GREEN}Trigger URL: $url/v1/api/plants/{id}/trigger-watering${NC}"
        
    else
        print_error "Failed to get ngrok URL"
        return 1
    fi
}

# Function to stop ngrok
stop_ngrok() {
    if is_ngrok_running; then
        local pid=$(cat "$NGROK_PID_FILE")
        print_status "Stopping ngrok (PID: $pid)..."
        
        kill -TERM "$pid" 2>/dev/null || true
        
        # Wait for graceful shutdown
        for i in {1..5}; do
            if ! ps -p "$pid" > /dev/null 2>&1; then
                break
            fi
            sleep 1
        done
        
        # Force kill if still running
        if ps -p "$pid" > /dev/null 2>&1; then
            kill -KILL "$pid" 2>/dev/null || true
        fi
        
        rm -f "$NGROK_PID_FILE" "$NGROK_URL_FILE"
        print_success "Ngrok stopped"
    else
        print_warning "Ngrok is not running"
    fi
}

# Function to restart ngrok
restart_ngrok() {
    print_status "Restarting ngrok..."
    stop_ngrok
    sleep 2
    start_ngrok
}

# Function to show ngrok status
show_ngrok_status() {
    if is_ngrok_running; then
        local pid=$(cat "$NGROK_PID_FILE")
        print_success "Ngrok is running (PID: $pid)"
        
        local url=$(get_ngrok_url)
        if [ -n "$url" ]; then
            print_success "Public URL: $url"
            print_success "API Endpoint: $url/v1/api/"
            print_success "Sensor Data: $url/v1/api/sensor-data"
            print_success "API Docs: $url/docs"
        else
            print_warning "Could not retrieve public URL"
        fi
        
        print_status "Ngrok Dashboard: http://localhost:4040"
        
        # Test the tunnel
        if [ -n "$url" ] && curl -s "$url/docs" > /dev/null 2>&1; then
            print_success "Tunnel is working ✅"
        else
            print_warning "Tunnel may not be working properly ⚠️"
        fi
        
    else
        print_error "Ngrok is not running ❌"
        return 1
    fi
}

# Function to show ngrok logs
show_ngrok_logs() {
    local lines=${1:-50}
    
    if [ -f "$NGROK_LOG" ]; then
        print_status "Showing last $lines lines of ngrok logs:"
        tail -n "$lines" "$NGROK_LOG"
    else
        print_warning "No ngrok logs found"
    fi
}

# Function to run ngrok in daemon mode (keeps restarting)
run_ngrok_daemon() {
    print_status "Starting ngrok in daemon mode (auto-restart on failure)..."
    
    while true; do
        if ! is_ngrok_running; then
            print_warning "Ngrok not running, attempting to start..."
            start_ngrok
        else
            # Check if tunnel is actually working
            local url=$(get_ngrok_url)
            if [ -n "$url" ] && ! curl -s "$url/docs" > /dev/null 2>&1; then
                print_warning "Ngrok tunnel not responding, restarting..."
                restart_ngrok
            fi
        fi
        
        sleep 30  # Check every 30 seconds
    done
}

# Function to install ngrok (helper)
install_ngrok() {
    print_status "Installing ngrok..."
    
    if command -v apt &> /dev/null; then
        # Ubuntu/Debian
        curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
        echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
        sudo apt update && sudo apt install -y ngrok
    elif command -v yum &> /dev/null; then
        # CentOS/RHEL
        sudo yum install -y ngrok
    elif command -v dnf &> /dev/null; then
        # Fedora
        sudo dnf install -y ngrok
    else
        print_error "Automatic installation not supported for this system"
        print_status "Please install ngrok manually from https://ngrok.com/download"
        return 1
    fi
    
    if command -v ngrok &> /dev/null; then
        print_success "Ngrok installed successfully!"
        print_warning "Don't forget to add your auth token:"
        print_status "ngrok config add-authtoken YOUR_TOKEN"
        return 0
    else
        print_error "Ngrok installation failed"
        return 1
    fi
}

# Main script logic
case "${1:-start}" in
    start)
        start_ngrok
        ;;
    stop)
        stop_ngrok
        ;;
    restart)
        restart_ngrok
        ;;
    status)
        show_ngrok_status
        ;;
    logs)
        show_ngrok_logs "${2:-50}"
        ;;
    daemon)
        run_ngrok_daemon
        ;;
    install)
        install_ngrok
        ;;
    url)
        if url=$(get_ngrok_url); then
            echo "$url"
        else
            print_error "Could not get ngrok URL"
            exit 1
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs [lines]|daemon|install|url}"
        echo ""
        echo "Commands:"
        echo "  start    - Start ngrok tunnel"
        echo "  stop     - Stop ngrok tunnel" 
        echo "  restart  - Restart ngrok tunnel"
        echo "  status   - Show ngrok status and URL"
        echo "  logs     - Show ngrok logs"
        echo "  daemon   - Run in daemon mode (auto-restart)"
        echo "  install  - Install ngrok (requires sudo)"
        echo "  url      - Get current public URL"
        echo ""
        echo "Examples:"
        echo "  $0 start                    # Start tunnel"
        echo "  $0 status                   # Show status and URL"
        echo "  nohup $0 daemon &           # Run daemon in background"
        echo "  URL=\$($0 url)              # Get URL in script"
        exit 1
        ;;
esac
