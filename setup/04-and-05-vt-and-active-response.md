# 🦠 04 — VirusTotal Integration

> Configure Wazuh to automatically query VirusTotal when FIM detects a new or modified file. Gives instant malware verdicts without manual lookup.

---

## How It Works

```
New file detected by FIM
        ↓
Wazuh Manager extracts SHA256 hash
        ↓
Custom integration queries VirusTotal API
        ↓
VT returns detection ratio (e.g. 12/72 engines)
        ↓
Wazuh generates alert with VT verdict
        ↓
Dashboard shows enriched alert
```

---

## Step 1 — Get VirusTotal API Key

1. Create free account at [virustotal.com](https://www.virustotal.com)
2. Go to your profile → API Key
3. Free tier: 4 requests/minute, 500/day

---

## Step 2 — Enable Integration in ossec.conf

On the **Wazuh Manager**, edit `/var/ossec/etc/ossec.conf`:

```xml
<ossec_config>

  <!-- VirusTotal Integration -->
  <integration>
    <name>virustotal</name>
    <api_key>YOUR_VIRUSTOTAL_API_KEY_HERE</api_key>
    <rule_id>554,550</rule_id>     <!-- FIM: file added (554) or modified (550) -->
    <alert_format>json</alert_format>
  </integration>

  <!-- Also query VT on high-severity alerts -->
  <integration>
    <name>virustotal</name>
    <api_key>YOUR_VIRUSTOTAL_API_KEY_HERE</api_key>
    <level>12</level>              <!-- Level 12+ alerts -->
    <alert_format>json</alert_format>
  </integration>

</ossec_config>
```

```bash
sudo systemctl restart wazuh-manager
```

---

## Step 3 — Test the Integration

Drop a known test file (EICAR test string — harmless but detected by all AV):

```bash
echo 'X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*' \
  > /tmp/eicar_test.txt
```

Within 1–2 minutes, check the Wazuh Dashboard → Alerts. You should see:

```
Rule: 87105 — VirusTotal: Alert - No records in VirusTotal database
  OR
Rule: 87103 — VirusTotal: Alert - X engines detected this file
```

---

## Step 4 — Custom Alert Rule for VT Detections

Add to `/var/ossec/etc/rules/custom_virustotal.xml`:

```xml
<group name="virustotal,">

  <!-- Malware confirmed by VT -->
  <rule id="100050" level="15">
    <if_sid>87105</if_sid>
    <field name="virustotal.malicious">^[1-9]</field>
    <description>VirusTotal: Malware detected - $(virustotal.malicious) engines flagged $(file)</description>
    <mitre>
      <id>T1204</id>
    </mitre>
    <group>malware,virustotal,</group>
  </rule>

  <!-- High confidence malware (5+ engines) -->
  <rule id="100051" level="15">
    <if_sid>87105</if_sid>
    <field name="virustotal.malicious">\b([5-9]|[1-9][0-9])\b</field>
    <description>VirusTotal: HIGH CONFIDENCE MALWARE - $(virustotal.malicious) engines detected $(file)</description>
    <mitre>
      <id>T1204</id>
    </mitre>
    <group>malware,virustotal,critical,</group>
  </rule>

</group>
```

---
---

# ⚡ 05 — Active Response Setup (Auto IP Blocking)

> Automatically block attacker IPs when Wazuh detects brute force or other high-severity attacks.

---

## How Active Response Works

```
Brute force detected (rule fires)
        ↓
Wazuh Manager sends command to agent
        ↓
Agent runs firewall-drop script
        ↓
Attacker IP blocked via iptables/firewalld
        ↓
Block removed after timeout (default: 600s)
```

---

## Step 1 — Configure Active Response in ossec.conf

On the **Wazuh Manager** (`/var/ossec/etc/ossec.conf`):

```xml
<ossec_config>

  <!-- Define the blocking command -->
  <command>
    <name>firewall-drop</name>
    <executable>firewall-drop</executable>
    <timeout_allowed>yes</timeout_allowed>
  </command>

  <!-- Apply to SSH brute force -->
  <active-response>
    <command>firewall-drop</command>
    <location>local</location>         <!-- Block on the agent being attacked -->
    <rules_id>5763</rules_id>          <!-- Wazuh built-in SSH brute force rule -->
    <timeout>600</timeout>             <!-- Unblock after 10 minutes -->
  </active-response>

  <!-- Apply to Windows RDP brute force -->
  <active-response>
    <command>firewall-drop</command>
    <location>local</location>
    <rules_id>60204</rules_id>         <!-- RDP brute force rule -->
    <timeout>600</timeout>
  </active-response>

  <!-- Apply to our custom rules -->
  <active-response>
    <command>firewall-drop</command>
    <location>local</location>
    <rules_id>100001,100002,100003</rules_id>
    <timeout>3600</timeout>            <!-- Block for 1 hour on confirmed attack -->
  </active-response>

</ossec_config>
```

---

## Step 2 — Verify Active Response Script Exists

```bash
ls -la /var/ossec/active-response/bin/firewall-drop
# Should exist. If not:
sudo cp /var/ossec/active-response/bin/firewall-drop.sh \
        /var/ossec/active-response/bin/firewall-drop
sudo chmod 750 /var/ossec/active-response/bin/firewall-drop
sudo chown root:wazuh /var/ossec/active-response/bin/firewall-drop
```

---

## Step 3 — Test Active Response

From the Wazuh Dashboard or CLI, manually trigger a block:

```bash
# On the Manager — manually block an IP for testing
sudo /var/ossec/bin/agent_control -b 192.168.1.99 -f firewall-drop -u 001
# Replace 001 with your agent ID
```

Check on the agent:

```bash
# Linux agent — check iptables
sudo iptables -L INPUT -n | grep 192.168.1.99
# Should show DROP rule

# Check active response log
sudo cat /var/ossec/logs/active-responses.log
```

---

## Step 4 — Custom Active Response Script (Email Alert)

`/var/ossec/active-response/bin/notify-slack.sh` — Send Slack alert on block:

```bash
#!/bin/bash
# notify-slack.sh — Send Slack webhook on active response trigger

WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
ACTION=$1
USER=$2
IP=$3
RULE_ID=$4

if [ "$ACTION" = "add" ]; then
    MSG="🚨 *Wazuh Active Response*: IP \`${IP}\` blocked on agent. Rule ID: ${RULE_ID}"
    curl -s -X POST -H 'Content-type: application/json' \
      --data "{\"text\":\"${MSG}\"}" "$WEBHOOK_URL"
fi
```

```bash
sudo chmod 750 /var/ossec/active-response/bin/notify-slack.sh
```

---

## ✅ Active Response Working

Test by running Hydra against your Linux agent from Kali:

```bash
# From Kali
hydra -l root -P /usr/share/wordlists/rockyou.txt ssh://192.168.1.30

# Within ~30 seconds, Wazuh should:
# 1. Fire brute force alert (rule 5763)
# 2. Block Kali's IP on the agent
# 3. Hydra connection attempts start timing out
```
