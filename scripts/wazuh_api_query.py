#!/usr/bin/env python3
"""
wazuh_api_query.py — Wazuh REST API Query Tool
Author: Tobi Bolaji (@hijay166)

Query the Wazuh Manager REST API to pull alerts, agent status,
vulnerability reports, and active response logs.

Usage:
    python3 wazuh_api_query.py --host 192.168.1.10 --user admin --list-agents
    python3 wazuh_api_query.py --host 192.168.1.10 --user admin --alerts --level 10
    python3 wazuh_api_query.py --host 192.168.1.10 --user admin --vulns --agent-id 001
    python3 wazuh_api_query.py --host 192.168.1.10 --user admin --summary
"""

import argparse
import getpass
import json
import sys
from datetime import datetime, timedelta

try:
    import requests
    requests.packages.urllib3.disable_warnings()
except ImportError:
    print("[!] Install requests: pip install requests")
    sys.exit(1)


# ── Client ───────────────────────────────────────────────────────────────────

class WazuhAPIClient:
    def __init__(self, host: str, user: str, password: str, port: int = 55000):
        self.base_url = f"https://{host}:{port}"
        self.user = user
        self.password = password
        self.token = None
        self.session = requests.Session()
        self.session.verify = False

    def authenticate(self):
        resp = self.session.post(
            f"{self.base_url}/security/user/authenticate?raw=true",
            auth=(self.user, self.password),
            timeout=15
        )
        if resp.status_code != 200:
            print(f"[!] Authentication failed: {resp.status_code}")
            sys.exit(1)
        self.token = resp.text.strip()
        self.session.headers.update({"Authorization": f"Bearer {self.token}"})
        print(f"[+] Authenticated to Wazuh at {self.base_url}")

    def _get(self, endpoint: str, params: dict = None) -> dict:
        try:
            resp = self.session.get(
                f"{self.base_url}{endpoint}",
                params=params,
                timeout=30
            )
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.ConnectionError:
            print(f"[!] Cannot connect to Wazuh at {self.base_url}")
            sys.exit(1)

    def get_agents(self) -> list:
        data = self._get("/agents", params={"limit": 500})
        return data.get("data", {}).get("affected_items", [])

    def get_alerts(self, level: int = 0, limit: int = 50) -> list:
        params = {"limit": limit, "sort": "-timestamp"}
        if level:
            params["level"] = f"{level}-15"
        data = self._get("/alerts", params=params)
        return data.get("data", {}).get("affected_items", [])

    def get_vulnerabilities(self, agent_id: str) -> list:
        data = self._get(f"/vulnerability/{agent_id}", params={"limit": 500, "severity": "critical,high"})
        return data.get("data", {}).get("affected_items", [])

    def get_sca_results(self, agent_id: str) -> dict:
        data = self._get(f"/sca/{agent_id}/checks/linux_audit")
        return data.get("data", {})

    def get_stats(self) -> dict:
        return self._get("/manager/stats/hourly").get("data", {})


# ── Display Functions ────────────────────────────────────────────────────────

def print_agents(agents: list):
    print(f"\n{'='*65}")
    print(f"  WAZUH AGENTS ({len(agents)} total)")
    print(f"{'='*65}")
    print(f"  {'ID':<6} {'NAME':<25} {'IP':<18} {'STATUS':<12} {'OS'}")
    print(f"  {'-'*60}")
    for a in agents:
        agent_id = a.get("id", "?")
        name = a.get("name", "?")[:24]
        ip = a.get("ip", "?")
        status = a.get("status", "?")
        os_name = a.get("os", {}).get("name", "?")[:20]
        status_icon = "🟢" if status == "active" else "🔴"
        print(f"  {agent_id:<6} {name:<25} {ip:<18} {status_icon} {status:<10} {os_name}")
    print()


def print_alerts(alerts: list, level: int):
    title = f"RECENT ALERTS" if not level else f"ALERTS (Level {level}+)"
    print(f"\n{'='*65}")
    print(f"  {title} ({len(alerts)} shown)")
    print(f"{'='*65}")

    level_icons = {
        range(1, 7): "🟢",
        range(7, 10): "🟡",
        range(10, 13): "🟠",
        range(13, 16): "🔴",
    }

    for alert in alerts:
        rule = alert.get("rule", {})
        rule_level = rule.get("level", 0)
        rule_id = rule.get("id", "?")
        description = rule.get("description", "?")[:55]
        agent = alert.get("agent", {}).get("name", "?")
        timestamp = alert.get("timestamp", "?")[:19].replace("T", " ")
        mitre = rule.get("mitre", {}).get("id", [])
        mitre_str = ", ".join(mitre[:2]) if mitre else ""

        icon = "🔴" if rule_level >= 13 else ("🟠" if rule_level >= 10 else ("🟡" if rule_level >= 7 else "🟢"))
        print(f"\n  {icon} Level {rule_level:>2} | Rule {rule_id} | {timestamp}")
        print(f"     Agent: {agent}")
        print(f"     Alert: {description}")
        if mitre_str:
            print(f"     MITRE: {mitre_str}")
    print()


def print_vulnerabilities(agent_id: str, vulns: list):
    print(f"\n{'='*65}")
    print(f"  VULNERABILITIES — Agent {agent_id} ({len(vulns)} critical/high)")
    print(f"{'='*65}")

    crit = [v for v in vulns if v.get("severity") == "Critical"]
    high = [v for v in vulns if v.get("severity") == "High"]

    print(f"  🔴 Critical: {len(crit)}   🟠 High: {len(high)}")
    print(f"  {'-'*60}")
    print(f"  {'CVE':<22} {'SEV':<10} {'PACKAGE':<25} {'VERSION'}")
    print(f"  {'-'*60}")
    for v in vulns[:30]:
        cve = v.get("cve", "?")
        sev = v.get("severity", "?")
        pkg = v.get("name", "?")[:24]
        ver = v.get("version", "?")[:15]
        icon = "🔴" if sev == "Critical" else "🟠"
        print(f"  {cve:<22} {icon} {sev:<8} {pkg:<25} {ver}")
    if len(vulns) > 30:
        print(f"\n  ... and {len(vulns)-30} more.")
    print()


def print_summary(client):
    agents = client.get_agents()
    active = sum(1 for a in agents if a.get("status") == "active")
    disconnected = sum(1 for a in agents if a.get("status") == "disconnected")

    alerts = client.get_alerts(limit=500)
    critical = sum(1 for a in alerts if a.get("rule", {}).get("level", 0) >= 13)
    high = sum(1 for a in alerts if 10 <= a.get("rule", {}).get("level", 0) < 13)
    medium = sum(1 for a in alerts if 7 <= a.get("rule", {}).get("level", 0) < 10)

    print(f"\n{'='*50}")
    print(f"  WAZUH SOC SUMMARY")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}")
    print(f"  AGENTS")
    print(f"  ┌ Active       : 🟢 {active}")
    print(f"  └ Disconnected : 🔴 {disconnected}")
    print(f"\n  RECENT ALERTS (last 500)")
    print(f"  ┌ Critical (13+): 🔴 {critical}")
    print(f"  ├ High (10-12)  : 🟠 {high}")
    print(f"  └ Medium (7-9)  : 🟡 {medium}")
    print(f"{'='*50}\n")


# ── CLI ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Wazuh REST API Query Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 wazuh_api_query.py --host 192.168.1.10 --user admin --summary
  python3 wazuh_api_query.py --host 192.168.1.10 --user admin --list-agents
  python3 wazuh_api_query.py --host 192.168.1.10 --user admin --alerts --level 10
  python3 wazuh_api_query.py --host 192.168.1.10 --user admin --vulns --agent-id 001
        """
    )
    parser.add_argument("--host", required=True, help="Wazuh Manager IP")
    parser.add_argument("--user", default="admin", help="Wazuh API username")
    parser.add_argument("--port", type=int, default=55000, help="Wazuh API port")
    parser.add_argument("--summary", action="store_true", help="Show SOC summary dashboard")
    parser.add_argument("--list-agents", action="store_true", help="List all agents")
    parser.add_argument("--alerts", action="store_true", help="Show recent alerts")
    parser.add_argument("--level", type=int, default=0, help="Minimum alert level (1-15)")
    parser.add_argument("--vulns", action="store_true", help="Show vulnerabilities for agent")
    parser.add_argument("--agent-id", help="Agent ID for vulnerability scan")

    args = parser.parse_args()

    password = getpass.getpass(f"Password for {args.user}@{args.host}: ")

    client = WazuhAPIClient(host=args.host, user=args.user, password=password, port=args.port)
    client.authenticate()

    if args.summary:
        print_summary(client)
    elif args.list_agents:
        agents = client.get_agents()
        print_agents(agents)
    elif args.alerts:
        alerts = client.get_alerts(level=args.level, limit=50)
        print_alerts(alerts, args.level)
    elif args.vulns:
        if not args.agent_id:
            print("[!] --agent-id required for vulnerability scan")
            sys.exit(1)
        vulns = client.get_vulnerabilities(args.agent_id)
        print_vulnerabilities(args.agent_id, vulns)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
