#!/bin/bash

# PlantPulse Backend Production Setup Script
# Sets up the backend to run persistently on Linux server

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_header() {
    echo -e "\n${BLUE}================================${NC}"
    echo -e "${BLUE} PlantPulse Production Setup${NC}"
    echo -e "${BLUE}================================${NC}\n"
}

print_step() {
    echo -e "${GREEN}[STEP]${NC} $1"
}

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="plantpulse-backend"

print_header

# Check if running as root for systemd setup
if [[ $EUID -eq 0 ]]; then
    print_warning "Running as root. This is recommended for initial setup."
    SETUP_SYSTEMD=true
else
    print_info "Not running as root. Will skip systemd service installation."
    SETUP_SYSTEMD=false
fi

# Step 1: Make scripts executable
print_step "Making scripts executable..."
chmod +x "$SCRIPT_DIR/start_backend.sh"
chmod +x "$SCRIPT_DIR/monitor_backend.sh"
chmod +x "$SCRIPT_DIR/start_ngrok.sh"
chmod +x "$SCRIPT_DIR/start_full_stack.sh"
chmod +x "$SCRIPT_DIR/setup_production.sh"
print_success "Scripts are now executable"

# Step 2: Create logs directory
print_step "Creating logs directory..."
mkdir -p "$SCRIPT_DIR/logs"
print_success "Logs directory created"

# Step 3: Check dependencies
print_step "Checking dependencies..."

# Check Docker
if command -v docker &> /dev/null; then
    print_success "Docker is installed ✅"
    DOCKER_AVAILABLE=true
    
    if command -v docker-compose &> /dev/null; then
        print_success "Docker Compose is installed ✅"
    else
        print_warning "Docker Compose not found. Install it for easier deployment."
    fi
else
    print_warning "Docker not found. Will use Python directly."
    DOCKER_AVAILABLE=false
fi

# Check Python
if command -v python3 &> /dev/null; then
    print_success "Python 3 is installed ✅"
elif command -v python &> /dev/null; then
    print_success "Python is installed ✅"
else
    print_error "Python not found! Please install Python 3."
    exit 1
fi

# Check curl
if command -v curl &> /dev/null; then
    print_success "curl is installed ✅"
else
    print_error "curl not found! Please install curl for health checks."
    exit 1
fi

# Step 4: Setup systemd service (if running as root)
if [ "$SETUP_SYSTEMD" = true ]; then
    print_step "Setting up systemd service..."
    
    # Update service file with correct paths
    SERVICE_FILE="$SCRIPT_DIR/plantpulse-backend.service"
    SYSTEMD_SERVICE="/etc/systemd/system/$SERVICE_NAME.service"
    
    # Replace placeholder paths in service file
    sed -e "s|/path/to/your/PlantPulse/backend|$SCRIPT_DIR|g" \
        "$SERVICE_FILE" > "/tmp/$SERVICE_NAME.service"
    
    # Copy to systemd directory
    cp "/tmp/$SERVICE_NAME.service" "$SYSTEMD_SERVICE"
    
    # Reload systemd and enable service
    systemctl daemon-reload
    systemctl enable "$SERVICE_NAME"
    
    print_success "Systemd service installed and enabled"
    print_info "Service commands:"
    print_info "  sudo systemctl start $SERVICE_NAME    # Start service"
    print_info "  sudo systemctl stop $SERVICE_NAME     # Stop service"
    print_info "  sudo systemctl status $SERVICE_NAME   # Check status"
    print_info "  sudo systemctl logs $SERVICE_NAME     # View logs"
else
    print_info "Skipping systemd setup (not running as root)"
fi

# Step 5: Setup environment
print_step "Setting up environment..."

# Check if .env file exists
if [ ! -f "$SCRIPT_DIR/.env" ]; then
    print_warning ".env file not found. Creating template..."
    cat > "$SCRIPT_DIR/.env" << EOF
# PlantPulse Backend Environment Configuration
DATABASE_URL=postgresql://testuser:testpassword@localhost:5433/plantpulse_db
ACCESS_TOKEN_EXPIRE_MINUTES=30
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Production settings
PYTHONPATH=$SCRIPT_DIR
LOG_LEVEL=INFO
EOF
    print_warning "Please edit .env file with your actual configuration!"
else
    print_success ".env file already exists ✅"
fi

# Step 6: Test the setup
print_step "Testing the setup..."

# Test start script
if "$SCRIPT_DIR/start_backend.sh" status > /dev/null 2>&1; then
    print_info "Backend is already running"
else
    print_info "Backend is not running (this is normal for first setup)"
fi

# Test monitor script
if "$SCRIPT_DIR/monitor_backend.sh" check > /dev/null 2>&1; then
    print_success "Monitor script works ✅"
else
    print_info "Monitor script ready (backend needs to be running for full test)"
fi

# Step 7: Setup completion
print_step "Setup complete! 🚀"

echo -e "\n${GREEN}=== Next Steps ===${NC}"
echo -e "1. ${BLUE}Edit configuration:${NC}"
echo -e "   nano $SCRIPT_DIR/.env"
echo -e ""
echo -e "2. ${BLUE}Start the backend:${NC}"
if [ "$SETUP_SYSTEMD" = true ]; then
    echo -e "   sudo systemctl start $SERVICE_NAME"
    echo -e "   ${YELLOW}OR${NC}"
fi
echo -e "   $SCRIPT_DIR/start_backend.sh start"
echo -e "   ${YELLOW}OR (with ngrok tunnel):${NC}"
echo -e "   $SCRIPT_DIR/start_full_stack.sh start"
echo -e ""
echo -e "3. ${BLUE}Monitor the backend:${NC}"
echo -e "   $SCRIPT_DIR/monitor_backend.sh check"
echo -e "   ${YELLOW}OR${NC}"
echo -e "   nohup $SCRIPT_DIR/monitor_backend.sh monitor &"
echo -e ""
echo -e "4. ${BLUE}Keep it running after SSH disconnect:${NC}"
if [ "$SETUP_SYSTEMD" = true ]; then
    echo -e "   ${GREEN}Systemd service will auto-start on boot${NC}"
else
    echo -e "   nohup $SCRIPT_DIR/start_backend.sh daemon &"
fi
echo -e ""
echo -e "5. ${BLUE}Check status anytime:${NC}"
echo -e "   $SCRIPT_DIR/start_backend.sh status"
echo -e "   $SCRIPT_DIR/monitor_backend.sh check"
echo -e ""

# Show useful information
print_info "Backend will be available at:"
LOCAL_IP=$(hostname -I | awk '{print $1}' 2>/dev/null || echo "YOUR_SERVER_IP")
echo -e "  ${GREEN}http://$LOCAL_IP:8000/docs${NC} (API Documentation)"
echo -e "  ${GREEN}http://$LOCAL_IP:8000${NC} (API Endpoint)"

echo -e "\n${GREEN}=== Log Files ===${NC}"
echo -e "  Backend logs: $SCRIPT_DIR/logs/backend.log"
echo -e "  Error logs:   $SCRIPT_DIR/logs/backend_error.log"
echo -e "  Monitor logs: $SCRIPT_DIR/logs/monitor.log"
echo -e "  Alert logs:   $SCRIPT_DIR/logs/alerts.log"

echo -e "\n${BLUE}Setup completed successfully! 🎉${NC}"
