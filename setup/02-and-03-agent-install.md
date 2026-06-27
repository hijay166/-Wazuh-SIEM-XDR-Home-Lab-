# 🐧 02 — Wazuh Agent Installation (Linux)

> Deploy the Wazuh agent on Ubuntu/Debian endpoints and enrol them with the Wazuh Manager.

---

## Step 1 — Add Wazuh Repository

```bash
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH | \
  gpg --no-default-keyring --keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import
chmod 644 /usr/share/keyrings/wazuh.gpg

echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] \
  https://packages.wazuh.com/4.x/apt/ stable main" | \
  sudo tee /etc/apt/sources.list.d/wazuh.list

sudo apt-get update
```

---

## Step 2 — Install Agent

```bash
# Replace WAZUH_MANAGER with your server IP
WAZUH_MANAGER="192.168.1.10" \
WAZUH_AGENT_NAME="ubuntu-workstation-01" \
sudo apt-get install wazuh-agent -y
```

---

## Step 3 — Enable and Start Agent

```bash
sudo systemctl daemon-reload
sudo systemctl enable wazuh-agent
sudo systemctl start wazuh-agent
```

---

## Step 4 — Verify Connection

```bash
sudo systemctl status wazuh-agent
# Should show: active (running)

# Check agent logs
sudo tail -f /var/ossec/logs/ossec.log
# Look for: "Connected to the server"
```

---

## Step 5 — Confirm Agent Appears in Dashboard

In Wazuh Dashboard → **Agents** → your new agent should show as **Active**.

---

## Step 6 — Configure Agent Log Collection

Edit `/var/ossec/etc/ossec.conf` on the agent:

```xml
<ossec_config>
  <client>
    <server>
      <address>192.168.1.10</address>
      <port>1514</port>
      <protocol>tcp</protocol>
    </server>
  </client>

  <!-- Collect auth logs -->
  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/auth.log</location>
  </localfile>

  <!-- Collect syslog -->
  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/syslog</location>
  </localfile>

  <!-- Collect dpkg logs -->
  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/dpkg.log</location>
  </localfile>

</ossec_config>
```

```bash
sudo systemctl restart wazuh-agent
```

---
---

# 🪟 03 — Wazuh Agent Installation (Windows)

> Deploy the Wazuh agent on Windows 10/11 or Windows Server endpoints.

---

## Step 1 — Download Agent Installer

Download the MSI from the Wazuh Manager's deployment section:

```
https://192.168.1.10/app/endpoints-summary
```

Or download directly:

```powershell
Invoke-WebRequest -Uri "https://packages.wazuh.com/4.x/windows/wazuh-agent-4.7.0-1.msi" `
  -OutFile "wazuh-agent.msi"
```

---

## Step 2 — Install via PowerShell (Silent)

```powershell
# Run as Administrator
msiexec.exe /i wazuh-agent.msi `
  WAZUH_MANAGER="192.168.1.10" `
  WAZUH_AGENT_NAME="windows-workstation-01" `
  WAZUH_REGISTRATION_SERVER="192.168.1.10" /q
```

---

## Step 3 — Start the Agent Service

```powershell
NET START WazuhSvc
```

Or via Services GUI: search "Wazuh" → Start.

---

## Step 4 — Enable Sysmon for Richer Logs (Recommended)

Sysmon dramatically improves Windows log visibility. Install with SwiftOnSecurity config:

```powershell
# Download Sysmon
Invoke-WebRequest -Uri "https://live.sysinternals.com/Sysmon64.exe" -OutFile "Sysmon64.exe"

# Download recommended config
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/SwiftOnSecurity/sysmon-config/master/sysmonconfig-export.xml" `
  -OutFile "sysmonconfig.xml"

# Install
.\Sysmon64.exe -accepteula -i sysmonconfig.xml
```

---

## Step 5 — Configure ossec.conf on Windows Agent

Location: `C:\Program Files (x86)\ossec-agent\ossec.conf`

```xml
<ossec_config>
  <client>
    <server>
      <address>192.168.1.10</address>
      <port>1514</port>
      <protocol>tcp</protocol>
    </server>
  </client>

  <!-- Windows Event Logs -->
  <localfile>
    <log_format>eventchannel</log_format>
    <location>Security</location>
  </localfile>

  <localfile>
    <log_format>eventchannel</log_format>
    <location>System</location>
  </localfile>

  <localfile>
    <log_format>eventchannel</log_format>
    <location>Application</location>
  </localfile>

  <!-- Sysmon logs (if installed) -->
  <localfile>
    <log_format>eventchannel</log_format>
    <location>Microsoft-Windows-Sysmon/Operational</location>
  </localfile>

  <!-- PowerShell logs -->
  <localfile>
    <log_format>eventchannel</log_format>
    <location>Microsoft-Windows-PowerShell/Operational</location>
  </localfile>

</ossec_config>
```

Restart the service:

```powershell
NET STOP WazuhSvc
NET START WazuhSvc
```

---

## ✅ Agent Active

Check Dashboard → Agents → agent shows **Active** in green.  
You should start seeing Windows Security events flowing into the SIEM within 1–2 minutes.
