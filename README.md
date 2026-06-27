# -Wazuh-SIEM-XDR-Home-Lab-
 Wazuh SIEM/XDR Home Lab  for SIEM simulation 
# 🛡️ Wazuh SIEM Home Lab

> A fully documented Wazuh SIEM deployment for real-time threat detection, log analysis, file integrity monitoring, and vulnerability assessment. Built to simulate an enterprise SOC blue team environment with custom detection rules mapped to MITRE ATT&CK.

**Author:** Tobi Bolaji (@hijay166)  
**Role:** SOC Analyst | MSc Cybersecurity Student  
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Tobi_Bolaji-blue)](https://linkedin.com/in/tobi-bolaji-0861b218b/)
[![GitHub](https://img.shields.io/badge/GitHub-hijay166-black)](https://github.com/hijay166)

---

## 🏗️ Lab Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        HOME LAB NETWORK                             │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │             WAZUH SERVER (Ubuntu 22.04)                      │   │
│  │             IP: 192.168.1.10                                 │   │
│  │                                                              │   │
│  │   ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │   │
│  │   │  Wazuh      │  │  Wazuh       │  │  OpenSearch      │   │   │
│  │   │  Manager    │  │  Indexer     │  │  Dashboards      │   │   │
│  │   │  :1514/1515 │  │  :9200       │  │  :443            │   │   │
│  │   └─────────────┘  └──────────────┘  └──────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                     │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐     │
│  │  Windows 10     │  │  Ubuntu 22.04   │  │  Kali Linux     │     │
│  │  Agent          │  │  Agent          │  │  (Attacker)     │     │
│  │  192.168.1.20   │  │  192.168.1.30   │  │  192.168.1.99   │     │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🧩 Wazuh Components

| Component | Role |
|-----------|------|
| **Wazuh Manager** | Receives and analyses agent logs, runs detection rules |
| **Wazuh Indexer** | OpenSearch-based storage for all security events |
| **Wazuh Dashboard** | Web UI for alerts, compliance, FIM, vulnerability data |
| **Wazuh Agent** | Installed on endpoints — forwards logs to Manager |

---

## 📋 Features Demonstrated

| Feature | Description |
|---------|-------------|
| ✅ Log Analysis | Windows & Linux syslog, auth logs, application logs |
| ✅ File Integrity Monitoring (FIM) | Detects unauthorised file changes on critical paths |
| ✅ Vulnerability Detection | CVE scan of installed packages on agents |
| ✅ Custom Detection Rules | MITRE ATT&CK-mapped rules for brute force, persistence, privesc |
| ✅ Active Response | Auto-blocks attacking IPs using firewalld/iptables |
| ✅ MITRE ATT&CK Integration | All alerts tagged with ATT&CK techniques |
| ✅ Compliance Dashboards | PCI-DSS, GDPR, HIPAA built-in views |
| ✅ VirusTotal Integration | Auto-queries VT on new file hashes detected by FIM |

---

## 📁 Repository Structure

```
wazuh-siem-lab/
├── README.md
├── setup/
│   ├── 01-wazuh-server-install.md
│   ├── 02-agent-install-linux.md
│   ├── 03-agent-install-windows.md
│   ├── 04-virustotal-integration.md
│   └── 05-active-response-setup.md
├── rules/
│   ├── custom_brute_force.xml
│   ├── custom_persistence.xml
│   ├── custom_privesc.xml
│   ├── custom_lateral_movement.xml
│   └── custom_data_exfil.xml
├── decoders/
│   └── custom_decoders.xml
├── scripts/
│   ├── active_response_block.sh
│   ├── vt_alert_enricher.py
│   └── wazuh_api_query.py
├── docs/
│   ├── alert-tuning-guide.md
│   ├── mitre-mapping.md
│   └── findings-report.md
└── screenshots/
    └── (add your Wazuh dashboard screenshots here)
```

---

## 🚨 Custom Rules Summary

| Rule ID | Detection | MITRE | Severity |
|---------|-----------|-------|----------|
| 100001 | SSH Brute Force (10+ failures) | T1110 | High |
| 100002 | Windows RDP Brute Force | T1110 | High |
| 100003 | Login Success After Brute Force | T1110 | Critical |
| 100010 | New Cron Job Created | T1053.003 | Medium |
| 100011 | SUID Binary Modified | T1548.001 | High |
| 100012 | New Systemd Service Added | T1543.002 | Medium |
| 100020 | Mimikatz Keyword Detected | T1003.001 | Critical |
| 100021 | Pass-the-Hash Logon (Type 3, NTLM) | T1550.002 | Critical |
| 100030 | Large Outbound File Transfer | T1048 | High |
| 100031 | Suspicious Long DNS Query | T1071.004 | Medium |

---

## 🔥 Attack Scenarios Simulated

1. **SSH Brute Force** — Hydra against Linux agent → active response auto-blocked attacker IP
2. **Privilege Escalation** — Modified `/etc/sudoers` → FIM alert triggered, tagged T1548
3. **Credential Dumping** — Mimikatz on Windows agent → Critical alert rule 100020
4. **Persistence via Cron** — Reverse shell cron job added → rule 100010 fired
5. **Data Exfiltration** — Large SCP transfer → rule 100030 flagged outbound anomaly

---

## 📌 Connect

- GitHub: [github.com/hijay166](https://github.com/hijay166)
- LinkedIn: [linkedin.com/in/tobi-bolaji-0861b218b](https://linkedin.com/in/tobi-bolaji-0861b218b/)
