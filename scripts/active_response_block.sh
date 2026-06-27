#!/bin/bash
# active_response_block.sh — Wazuh Active Response: IP Blocking Script
# Author: Tobi Bolaji (@hijay166)
#
# This script is called by Wazuh Manager when an active response is triggered.
# It blocks/unblocks attacker IPs using iptables (Linux) or netsh (Windows).
#
# Wazuh passes arguments as:
#   $1 = action (add / delete)
#   $2 = username (unused here)
#   $3 = IP address to block
#   $4 = Alert ID
#   $5 = Rule ID
#   $6 = Agent name
#
# Deploy to: /var/ossec/active-response/bin/active_response_block.sh
# Permissions: chmod 750, chown root:wazuh

set -euo pipefail

# ── Config ──────────────────────────────────────────────────────────────────

LOG_FILE="/var/ossec/logs/active-responses.log"
FIREWALL_CMD=$(command -v firewall-cmd 2>/dev/null || echo "")
IPTABLES=$(command -v iptables 2>/dev/null || echo "")

# Whitelist — never block these IPs (management, monitoring)
WHITELIST=(
    "127.0.0.1"
    "192.168.1.10"    # Wazuh Manager
    "192.168.1.1"     # Gateway
)

# ── Arguments ────────────────────────────────────────────────────────────────

ACTION="${1:-}"
USER="${2:-}"
IP="${3:-}"
ALERT_ID="${4:-}"
RULE_ID="${5:-}"

# ── Logging ──────────────────────────────────────────────────────────────────

log() {
    local level="$1"
    local msg="$2"
    echo "$(date '+%Y-%m-%d %H:%M:%S') [${level}] active_response_block: IP=${IP} Action=${ACTION} Rule=${RULE_ID} | ${msg}" \
        >> "${LOG_FILE}"
}

# ── Whitelist Check ───────────────────────────────────────────────────────────

is_whitelisted() {
    for wl_ip in "${WHITELIST[@]}"; do
        if [[ "${IP}" == "${wl_ip}" ]]; then
            return 0
        fi
    done
    return 1
}

# ── Validate IP ───────────────────────────────────────────────────────────────

validate_ip() {
    local ip="$1"
    if [[ ! "${ip}" =~ ^[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}$ ]]; then
        log "ERROR" "Invalid IP format: ${ip}"
        exit 1
    fi
}

# ── Block / Unblock ──────────────────────────────────────────────────────────

block_ip() {
    if [[ -n "${FIREWALL_CMD}" ]]; then
        # Use firewalld if available
        firewall-cmd --zone=drop --add-source="${IP}" --permanent 2>/dev/null
        firewall-cmd --reload 2>/dev/null
        log "INFO" "Blocked via firewalld"
    elif [[ -n "${IPTABLES}" ]]; then
        # Fall back to iptables
        iptables -I INPUT -s "${IP}" -j DROP
        iptables -I FORWARD -s "${IP}" -j DROP
        log "INFO" "Blocked via iptables"
    else
        log "ERROR" "No firewall tool available (no firewalld or iptables)"
        exit 1
    fi

    echo "$(date '+%Y-%m-%d %H:%M:%S') BLOCK ${IP} Rule:${RULE_ID} Alert:${ALERT_ID}" \
        >> /var/ossec/logs/blocked_ips.log
}

unblock_ip() {
    if [[ -n "${FIREWALL_CMD}" ]]; then
        firewall-cmd --zone=drop --remove-source="${IP}" --permanent 2>/dev/null || true
        firewall-cmd --reload 2>/dev/null
        log "INFO" "Unblocked via firewalld"
    elif [[ -n "${IPTABLES}" ]]; then
        iptables -D INPUT -s "${IP}" -j DROP 2>/dev/null || true
        iptables -D FORWARD -s "${IP}" -j DROP 2>/dev/null || true
        log "INFO" "Unblocked via iptables"
    fi
}

# ── Main ─────────────────────────────────────────────────────────────────────

main() {
    if [[ -z "${ACTION}" || -z "${IP}" ]]; then
        log "ERROR" "Missing arguments. Usage: $0 <add|delete> <user> <ip> <alert_id> <rule_id>"
        exit 1
    fi

    validate_ip "${IP}"

    if is_whitelisted; then
        log "WARN" "IP ${IP} is whitelisted — skipping block"
        exit 0
    fi

    case "${ACTION}" in
        add)
            log "INFO" "Blocking attacker IP"
            block_ip
            ;;
        delete)
            log "INFO" "Unblocking IP (timeout or manual)"
            unblock_ip
            ;;
        *)
            log "ERROR" "Unknown action: ${ACTION}"
            exit 1
            ;;
    esac
}

main "$@"
