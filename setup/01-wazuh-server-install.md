# 📦 01 — Wazuh Server Installation Guide

> Install Wazuh Manager, Indexer, and Dashboard on Ubuntu 22.04 LTS using the official quick-start script.

**Minimum specs:** 4 CPU cores, 8GB RAM, 50GB disk  
**OS:** Ubuntu 22.04 LTS (recommended)

---

## Step 1 — Update System

```bash
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install curl wget apt-transport-https -y
```

---

## Step 2 — Download and Run Wazuh Install Assistant

```bash
curl -sO https://packages.wazuh.com/4.7/wazuh-install.sh
curl -sO https://packages.wazuh.com/4.7/config.yml
```

Edit `config.yml` to set your server IP:

```yaml
nodes:
  indexer:
    - name: node-1
      ip: "192.168.1.10"       # ← Your Wazuh server IP

  server:
    - name: wazuh-1
      ip: "192.168.1.10"

  dashboard:
    - name: dashboard
      ip: "192.168.1.10"
```

Run the installer:

```bash
sudo bash wazuh-install.sh -a
```

This installs all three components (Manager, Indexer, Dashboard) on a single node. Installation takes 5–10 minutes.

At the end you will see:

```
INFO: --- Summary ---
INFO: You can access the web interface https://192.168.1.10
    User: admin
    Password: <GENERATED_PASSWORD>
```

**Save your password!**

---

## Step 3 — Verify Services Are Running

```bash
sudo systemctl status wazuh-manager
sudo systemctl status wazuh-indexer
sudo systemctl status wazuh-dashboard
```

All three should show `active (running)`.

---

## Step 4 — Access Dashboard

Open a browser and navigate to:

```
https://192.168.1.10
```

Login with:
- **Username:** `admin`
- **Password:** (from install output above)

Accept the self-signed SSL warning in your browser.

---

## Step 5 — Enable Services on Boot

```bash
sudo systemctl enable wazuh-manager
sudo systemctl enable wazuh-indexer
sudo systemctl enable wazuh-dashboard
```

---

## Step 6 — Verify Wazuh Manager is Listening

```bash
# Check agent connection ports
sudo ss -tlnp | grep -E '1514|1515|55000'
```

Expected output:
```
LISTEN  0  128  0.0.0.0:1514   (UDP — agent syslog)
LISTEN  0  128  0.0.0.0:1515   (TCP — agent enrollment)
LISTEN  0  128  0.0.0.0:55000  (TCP — REST API)
```

---

## Step 7 — Wazuh REST API Test

```bash
# Get auth token
TOKEN=$(curl -u admin:YOUR_PASSWORD -k -s -X POST \
  "https://localhost:55000/security/user/authenticate?raw=true")

# Test API
curl -k -X GET "https://localhost:55000/" \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
```

---

## Step 8 — Configure ossec.conf (Key Settings)

Location: `/var/ossec/etc/ossec.conf`

```xml
<ossec_config>

  <!-- Log analysis -->
  <global>
    <email_notification>no</email_notification>
    <logall>no</logall>
    <logall_json>no</logall_json>
  </global>

  <!-- Active Response — enable IP blocking -->
  <active-response>
    <disabled>no</disabled>
    <ca_store>/var/ossec/etc/rootcheck/db</ca_store>
  </active-response>

  <!-- File Integrity Monitoring -->
  <syscheck>
    <disabled>no</disabled>
    <frequency>300</frequency>                  <!-- Check every 5 minutes -->

    <!-- Monitor critical Linux paths -->
    <directories check_all="yes">/etc,/usr/bin,/usr/sbin</directories>
    <directories check_all="yes">/bin,/sbin</directories>

    <!-- Ignore noisy paths -->
    <ignore>/etc/mtab</ignore>
    <ignore>/etc/hosts.deny</ignore>
    <ignore>/etc/mail/statistics</ignore>
  </syscheck>

  <!-- Vulnerability Detection -->
  <vulnerability-detector>
    <enabled>yes</enabled>
    <interval>12h</interval>
    <run_on_start>yes</run_on_start>

    <provider name="canonical">
      <enabled>yes</enabled>
      <os>focal</os>
      <os>jammy</os>
      <update_interval>1h</update_interval>
    </provider>

    <provider name="msu">
      <enabled>yes</enabled>
      <update_interval>1h</update_interval>
    </provider>

  </vulnerability-detector>

</ossec_config>
```

After editing, restart the manager:

```bash
sudo systemctl restart wazuh-manager
```

---

## ✅ Installation Complete

You now have:
- Wazuh Manager receiving and analysing logs
- Wazuh Indexer storing all events
- Wazuh Dashboard at `https://192.168.1.10`

**Next step:** Install agents on your endpoints → see `02-agent-install-linux.md` and `03-agent-install-windows.md`
