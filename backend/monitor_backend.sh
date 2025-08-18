#!/bin/bash

# PlantPulse Backend Monitoring Script
# Monitors backend health and sends alerts/notifications

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"
MONITOR_LOG="$LOG_DIR/monitor.log"
ALERT_LOG="$LOG_DIR/alerts.log"
BACKEND_URL="http://localhost:8000"
CHECK_INTERVAL=60  # seconds
MAX_FAILURES=3
FAILURE_COUNT=0

# Create logs directory
mkdir -p "$LOG_DIR"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Logging function
log_message() {
    local level=$1
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "[$timestamp] [$level] $message" | tee -a "$MONITOR_LOG"
}

log_info() {
    log_message "INFO" "${BLUE}$@${NC}"
}

log_success() {
    log_message "SUCCESS" "${GREEN}$@${NC}"
}

log_warning() {
    log_message "WARNING" "${YELLOW}$@${NC}"
}

log_error() {
    log_message "ERROR" "${RED}$@${NC}"
}

log_alert() {
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo "[$timestamp] ALERT: $message" | tee -a "$ALERT_LOG"
    log_error "ALERT: $message"
}

# Health check functions
check_api_health() {
    local response_code
    local response_time
    
    # Check if API responds (try ngrok URL first, then local)
    local test_url="$BACKEND_URL"
    
    # If ngrok is running, use ngrok URL for testing
    if [ -f "$SCRIPT_DIR/ngrok_url.txt" ]; then
        local ngrok_url=$(cat "$SCRIPT_DIR/ngrok_url.txt" 2>/dev/null)
        if [ -n "$ngrok_url" ]; then
            test_url="$ngrok_url"
        fi
    fi
    
    if response_code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 10 --max-time 30 "$test_url/docs" 2>/dev/null); then
        if [ "$response_code" = "200" ]; then
            return 0
        else
            log_warning "API returned HTTP $response_code"
            return 1
        fi
    else
        log_error "API connection failed"
        return 1
    fi
}

check_database_health() {
    # Try to access a simple endpoint that uses the database
    local response_code
    
    if response_code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 10 --max-time 30 "$BACKEND_URL/api/users" 2>/dev/null); then
        if [ "$response_code" = "200" ] || [ "$response_code" = "401" ]; then
            # 200 = OK, 401 = Unauthorized (but API is working)
            return 0
        else
            log_warning "Database check returned HTTP $response_code"
            return 1
        fi
    else
        log_error "Database connection check failed"
        return 1
    fi
}

check_disk_space() {
    local usage
    usage=$(df "$SCRIPT_DIR" | awk 'NR==2 {print $5}' | sed 's/%//')
    
    if [ "$usage" -gt 90 ]; then
        log_alert "Disk space critical: ${usage}% used"
        return 1
    elif [ "$usage" -gt 80 ]; then
        log_warning "Disk space warning: ${usage}% used"
        return 0
    else
        return 0
    fi
}

check_memory_usage() {
    local mem_usage
    mem_usage=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
    
    if [ "$mem_usage" -gt 90 ]; then
        log_alert "Memory usage critical: ${mem_usage}%"
        return 1
    elif [ "$mem_usage" -gt 80 ]; then
        log_warning "Memory usage high: ${mem_usage}%"
        return 0
    else
        return 0
    fi
}

# Restart backend function
restart_backend() {
    log_warning "Attempting to restart backend..."
    
    if "$SCRIPT_DIR/start_backend.sh" restart; then
        log_success "Backend restart successful"
        FAILURE_COUNT=0
        return 0
    else
        log_error "Backend restart failed"
        return 1
    fi
}

# Send notification (customize this for your needs)
send_notification() {
    local message="$1"
    local severity="${2:-INFO}"
    
    # Log to alert file
    log_alert "$message"
    
    # Send email notification (if mail is configured)
    if command -v mail >/dev/null 2>&1; then
        echo "$message" | mail -s "PlantPulse Backend Alert - $severity" admin@yourdomain.com 2>/dev/null || true
    fi
    
    # Send to webhook/Slack/Discord (customize as needed)
    # curl -X POST -H 'Content-type: application/json' \
    #     --data '{"text":"PlantPulse Alert: '"$message"'"}' \
    #     YOUR_WEBHOOK_URL 2>/dev/null || true
}

# System stats function
show_stats() {
    local cpu_usage
    local mem_usage
    local disk_usage
    local uptime
    
    cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | sed 's/%us,//')
    mem_usage=$(free | awk 'NR==2{printf "%.1f", $3*100/$2}')
    disk_usage=$(df "$SCRIPT_DIR" | awk 'NR==2 {print $5}')
    uptime=$(uptime -p)
    
    log_info "System Stats - CPU: ${cpu_usage}%, Memory: ${mem_usage}%, Disk: ${disk_usage}, Uptime: ${uptime}"
}

# Main monitoring loop
monitor_loop() {
    log_info "Starting backend monitoring (check interval: ${CHECK_INTERVAL}s)"
    
    while true; do
        local health_ok=true
        
        # Check API health
        if ! check_api_health; then
            health_ok=false
            ((FAILURE_COUNT++))
        fi
        
        # Check database health
        if ! check_database_health; then
            health_ok=false
        fi
        
        # Check system resources
        check_disk_space || true
        check_memory_usage || true
        
        # Handle failures
        if [ "$health_ok" = true ]; then
            if [ $FAILURE_COUNT -gt 0 ]; then
                log_success "Backend health restored after $FAILURE_COUNT failures"
                send_notification "Backend health restored" "INFO"
            fi
            FAILURE_COUNT=0
            log_success "Backend health check passed ✅"
        else
            log_error "Backend health check failed (failure count: $FAILURE_COUNT)"
            
            if [ $FAILURE_COUNT -ge $MAX_FAILURES ]; then
                log_alert "Backend failed $FAILURE_COUNT consecutive health checks"
                send_notification "Backend failed $FAILURE_COUNT consecutive health checks - attempting restart" "CRITICAL"
                
                if restart_backend; then
                    send_notification "Backend successfully restarted after failures" "INFO"
                else
                    send_notification "Backend restart failed - manual intervention required" "CRITICAL"
                fi
            fi
        fi
        
        # Show stats every 10 minutes
        if [ $(($(date +%s) % 600)) -eq 0 ]; then
            show_stats
        fi
        
        sleep "$CHECK_INTERVAL"
    done
}

# One-time health check
check_once() {
    log_info "Performing one-time health check..."
    
    local overall_health=true
    
    log_info "Checking API health..."
    if check_api_health; then
        log_success "API health: OK ✅"
    else
        log_error "API health: FAILED ❌"
        overall_health=false
    fi
    
    log_info "Checking database health..."
    if check_database_health; then
        log_success "Database health: OK ✅"
    else
        log_error "Database health: FAILED ❌"
        overall_health=false
    fi
    
    log_info "Checking system resources..."
    check_disk_space && log_success "Disk space: OK ✅" || log_error "Disk space: WARNING ⚠️"
    check_memory_usage && log_success "Memory usage: OK ✅" || log_error "Memory usage: WARNING ⚠️"
    
    show_stats
    
    if [ "$overall_health" = true ]; then
        log_success "Overall health: HEALTHY ✅"
        return 0
    else
        log_error "Overall health: UNHEALTHY ❌"
        return 1
    fi
}

# Main script
case "${1:-check}" in
    monitor)
        monitor_loop
        ;;
    check)
        check_once
        ;;
    stats)
        show_stats
        ;;
    logs)
        local lines=${2:-50}
        echo "=== Monitor Logs ==="
        tail -n "$lines" "$MONITOR_LOG" 2>/dev/null || echo "No monitor logs found"
        echo ""
        echo "=== Alert Logs ==="
        tail -n "$lines" "$ALERT_LOG" 2>/dev/null || echo "No alert logs found"
        ;;
    *)
        echo "Usage: $0 {monitor|check|stats|logs [lines]}"
        echo ""
        echo "Commands:"
        echo "  monitor - Start continuous monitoring"
        echo "  check   - Perform one-time health check"
        echo "  stats   - Show current system stats"
        echo "  logs    - Show monitor and alert logs"
        echo ""
        echo "Examples:"
        echo "  $0 check                    # One-time health check"
        echo "  $0 logs 100                # Show last 100 log lines"
        echo "  nohup $0 monitor &          # Start monitoring in background"
        exit 1
        ;;
esac
