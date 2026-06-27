# 🗺️ MITRE ATT&CK Mapping — Wazuh Custom Rules

> All custom Wazuh detection rules in this lab are mapped to MITRE ATT&CK techniques. This document provides the full mapping for reference and documentation.

---

## Tactic: Initial Access

| Technique | ID | Rule ID | Description |
|-----------|-----|---------|-------------|
| Valid Accounts | T1078 | 100003 | Successful login after brute force |
| Phishing | T1566 | (Built-in Wazuh) | Email gateway log analysis |

---

## Tactic: Credential Access

| Technique | ID | Rule ID | Description |
|-----------|-----|---------|-------------|
| Brute Force | T1110 | 100001 | SSH brute force (10+ failures/2min) |
| Brute Force | T1110 | 100002 | RDP brute force |
| Brute Force | T1110 | 100004 | Web app brute force |
| Brute Force | T1110 | 100005 | FTP brute force |
| OS Credential Dumping: LSASS | T1003.001 | 100020 | Mimikatz detection |
| OS Credential Dumping: LSASS | T1003.001 | 100022 | LSASS process access |
| Steal or Forge Kerberos Tickets | T1558.001 | 100020 | Kerberos golden ticket attempt |

---

## Tactic: Privilege Escalation

| Technique | ID | Rule ID | Description |
|-----------|-----|---------|-------------|
| Abuse Elevation: SUID/SGID | T1548.001 | 100011 | SUID binary modified |
| Abuse Elevation: Sudo | T1548.003 | 100023 | Sudo command executed |
| Account Manipulation | T1098 | 100013 | Sudoers file modified |

---

## Tactic: Persistence

| Technique | ID | Rule ID | Description |
|-----------|-----|---------|-------------|
| Scheduled Task: Cron | T1053.003 | 100010 | New/modified cron job |
| Create or Modify System Process | T1543.002 | 100012 | New systemd service |
| Boot/Logon Autostart: Registry Run | T1547.001 | 100014 | Windows Run key modified |
| Scheduled Task: Windows Task | T1053.005 | 100015 | Windows scheduled task created |
| Account Manipulation | T1098 | 100013 | Privilege file modification |

---

## Tactic: Lateral Movement

| Technique | ID | Rule ID | Description |
|-----------|-----|---------|-------------|
| Remote Services: RDP | T1021.001 | 100030 | Multiple RDP hops |
| Remote Services: SMB/Windows Admin | T1021.002 | 100031 | High volume SMB connections |
| System Services: Service Execution | T1569.002 | 100032 | PsExec detected |
| Use Alt Auth: Pass the Hash | T1550.002 | 100021 | NTLM network logon anomaly |

---

## Tactic: Exfiltration

| Technique | ID | Rule ID | Description |
|-----------|-----|---------|-------------|
| Exfiltration Over Alt Protocol | T1048 | 100040 | Large outbound file transfer |
| Exfil Over C2 Channel: DNS | T1071.004 | 100041 | Long DNS query (tunnelling) |
| Exfil Over C2 Channel: DNS | T1071.004 | 100042 | High volume DNS TXT queries |

---

## Coverage Heatmap

```
Tactic              | Rules | Coverage
--------------------|-------|----------
Initial Access      |   1   | Low
Execution           |   1   | Low
Persistence         |   5   | Medium
Privilege Escalation|   4   | Medium
Defence Evasion     |   1   | Low
Credential Access   |   5   | Medium-High
Discovery           |   0   | None (built-in Wazuh)
Lateral Movement    |   4   | Medium
Collection          |   0   | Planned
C2                  |   2   | Low
Exfiltration        |   3   | Medium
Impact              |   0   | Planned
```

---

## Resources

- [MITRE ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/)
- [Wazuh MITRE ATT&CK Integration](https://documentation.wazuh.com/current/user-manual/ruleset/mitre.html)
- [ATT&CK for Enterprise](https://attack.mitre.org/matrices/enterprise/)
