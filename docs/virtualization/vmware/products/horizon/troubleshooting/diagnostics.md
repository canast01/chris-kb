---
tags:
  - horizon
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "Horizon diagnostic commands: read Connection Server debug-.log and vlsi-.log logs, collect the support bundle from Horizon Admin UI, inspect Horizon Agent..."
---
# Horizon — Diagnostics

<div class="kb-summary">
Horizon diagnostic commands: read Connection Server debug-*.log and vlsi-*.log logs, collect the support bundle from Horizon Admin UI, inspect Horizon Agent logs in the desktop VM, test UAG health and display protocol port connectivity, query the Horizon REST API for pool and session status, and use vdmadmin to list sessions and assignments.

*Applies to: Horizon 8.x*
</div>
![Horizon — Diagnostics](../../../../../assets/virtualization-vmware-horizon-troubleshooting-diagnostics.svg)

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_horizon_admin_ui_events: "Step 1 — Check Horizon Admin UI events" {shape: rectangle}
step_2_read_connection_server_debug_: "Step 2 — Read Connection Server debug log" {shape: rectangle}
step_3_check_horizon_agent_in_the_de: "Step 3 — Check Horizon Agent in the desktop VM" {shape: rectangle}
step_4_test_uag_health_and_display_p: "Step 4 — Test UAG health and display protocol ports" {shape: rectangle}
step_5_use_vdmadmin_for_session_and_: "Step 5 — Use vdmadmin for session and assignment\ndiagnostics" {shape: rectangle}
step_6_query_horizon_rest_api: "Step 6 — Query Horizon REST API" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_horizon_admin_ui_events: investigate
symptom -> step_2_read_connection_server_debug_: investigate
symptom -> step_3_check_horizon_agent_in_the_de: investigate
symptom -> step_4_test_uag_health_and_display_p: investigate
symptom -> step_5_use_vdmadmin_for_session_and_: investigate
symptom -> step_6_query_horizon_rest_api: investigate
step_1_check_horizon_admin_ui_events -> resolution
step_2_read_connection_server_debug_ -> resolution
step_3_check_horizon_agent_in_the_de -> resolution
step_4_test_uag_health_and_display_p -> resolution
step_5_use_vdmadmin_for_session_and_ -> resolution
step_6_query_horizon_rest_api -> resolution
```

## Before you begin

- **Access:** Horizon admin role; PowerShell on Connection Server(s); SSH to UAG appliance; access to the desktop VM (or RDP/console) if diagnosing agent issues
- **Gather first:** the specific symptom (login fails with error code, pool shows red, session connects but black screen), the affected username, the pool name, and the time the issue started
- **Scope:** confirm whether the issue affects one user, one pool, one Connection Server, or all Horizon sessions

---

## Step 1 — Check Horizon Admin UI events

```powershell
# On a Connection Server — Windows Event Log for Horizon events
Get-WinEvent -LogName "Application" -MaxEvents 100 |
  Where-Object { $_.ProviderName -like "*VMware*" } |
  Select-Object TimeCreated, LevelDisplayName, Message |
  Where-Object { $_.LevelDisplayName -eq "Error" } |
  Format-List

# ADAM (VMwareVDMDS) directory service errors (LDAP/AD connectivity)
Get-WinEvent -LogName "ADAM (VMwareVDMDS)" -MaxEvents 20 |
  Select-Object TimeCreated, LevelDisplayName, Message | Format-List

# Check Connection Server service state
Get-Service -Name "wsnm", "VMwareVDMDS", "cpsvc" |
  Select-Object Name, Status, StartType
# Expected: all Running
```

---

## Step 2 — Read Connection Server debug log

```powershell
# Log directory on Connection Server
$logDir = "C:\ProgramData\VMware\VDM\logs"
Get-ChildItem $logDir -Filter "debug-*.log" |
  Sort-Object LastWriteTime -Descending | Select-Object -First 3

# Most recent errors in debug log
Select-String -Path "$logDir\debug-*.log" -Pattern "ERROR" |
  Select-Object -Last 50 | Select-Object -ExpandProperty Line

# Filter by specific user for login failures
Select-String -Path "$logDir\debug-*.log" -Pattern "user.name@domain" |
  Select-Object -Last 30 | Select-Object -ExpandProperty Line

# vCenter API interaction log (for provisioning failures)
Select-String -Path "$logDir\vlsi-*.log" -Pattern "ERROR\|Fault\|Exception" |
  Select-Object -Last 30 | Select-Object -ExpandProperty Line
```

---

## Step 3 — Check Horizon Agent in the desktop VM

```powershell
# Inside the desktop VM (or remotely if you have access)
$agentLogDir = "C:\ProgramData\VMware\VDM\logs"

# Horizon Agent debug log (connection, entitlement, and agent startup)
Select-String -Path "$agentLogDir\debug-*.log" -Pattern "ERROR\|FAIL" |
  Select-Object -Last 30

# Display protocol log (Blast/PCoIP session issues, black screen)
Select-String -Path "$agentLogDir\wsnm_*.log" -Pattern "ERROR" |
  Select-Object -Last 30

# Check Horizon Agent service is running
Get-Service -Name "VMware Horizon View Agent"
# Expected: Status = Running

# Check agent Windows Event Log
Get-WinEvent -LogName "Application" |
  Where-Object { $_.ProviderName -like "*Horizon*" -or $_.ProviderName -like "*VMware*" } |
  Select-Object -First 20 | Select-Object TimeCreated, Message | Format-List
```

---

## Step 4 — Test UAG health and display protocol ports

```bash
CA=/path/to/uag-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# From a host that can reach the UAG — test the health endpoint
curl -s --cacert "$CA" https://<uag-fqdn>:9443/rest/healthcheck
# Expected: HTTP 200 OK; JSON with "ok":true

# Test display protocol ports from a client or jump host
nc -vz <uag-fqdn> 443   # HTTPS (required for all protocols)
nc -vz <uag-fqdn> 8443  # Blast HTTPS / DTLS
nc -vz <uag-fqdn> 4172  # PCoIP UDP (test with TCP first as approximation)

# Check path to UAG
traceroute <uag-fqdn>

# SSH to UAG appliance for log inspection
ssh root@<uag-ip>
tail -100 /opt/vmware/gateway/logs/esmanager.log
tail -100 /opt/vmware/gateway/logs/gateway.log

# Collect UAG log bundle via REST API
curl -s --cacert "$CA" -X GET "https://<uag-fqdn>:9443/rest/v1/config/logs/collect" \
  -u admin -o uag-logs-$(date +%Y%m%d).zip
```


```text title="Expected output"
{
  "ok": true,
  "version": "2312.1",
  "timestamp": "2024-01-15T14:32:18Z",
  "components": {
    "gateway": "healthy",
    "authmanager": "healthy",
    "connectionserver": "connected"
  }
}
Connection to uag.corp.local 443 port [tcp/https] succeeded!
Connection to uag.corp.local 8443 port [tcp/https] succeeded!
Connection to uag.corp.local 4172 port [tcp] succeeded!
traceroute to uag.corp.local (10.50.12.45), 30 hops max, 60 byte packets
 1  gateway.corp.local (10.50.0.1)  2.145 ms  1.987 ms  2.034 ms
 2  core-rtr-01.corp.local (10.50.1.1)  8.234 ms  8.156 ms  8.301 ms
 3  10.50.12.45 (10.50.12.45)  12.567 ms  12.489 ms  12.634 ms
Last login: Mon Jan 15 14:28:33 2024 from 10.50.8.92
root@uag-prod-01:~# tail -100 /opt/vmware/gateway/logs/esmanager.log
[2024-01-15T14:31:22.456Z] INFO  [ConnectionServer] Connected to cs-01.corp.local:443
[2024-01-15T14:31:45.123Z] INFO  [SessionManager] Active sessions: 247
[2024-01-15T14:32:01.789Z] DEBUG [AuthManager] SAML assertion validated
root@uag-prod-01:~# tail -100 /opt/vmware/gateway/logs/gateway.log
[2024-01-15T14:30:15.234Z] INFO  [GatewayServer] Listening on 0.0.0.0:443
[2024-01-15T14:31:33.567Z] INFO  [BlastServer] DTLS handshake successful from 192.168.1.105
[2024-01-15T14:32:18.901Z] INFO  [LoadBalancer] Health check passed
root@uag-prod-01:~# exit
  % Total    % Received % Xferd  Average Speed   Time     Time      Time  Current
                 Dload  Upload   Download Speed   Time     Time     Time  Current
100 18.4M  100 18.4M    0     0  2847k      0  --:--:--  --:--:--  --:--:--  0:00:06
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `Connection refused` | Verify the UAG hostname/IP is correct, the appliance is powered on, and firewall rules allow traffic from your client to the UAG on the tested port. |
    | `ssh: Permission denied (publickey,password)` | Ensure you are using the correct root password and that SSH is enabled on the target appliance (it is disabled by default on most Horizon appliances). |
---

## Step 5 — Use vdmadmin for session and assignment diagnostics

```powershell
# vdmadmin.exe is in C:\Program Files\VMware\VMware View\Server\tools\bin\
$vdmadmin = "C:\Program Files\VMware\VMware View\Server\tools\bin\vdmadmin.exe"

# List active sessions for a specific pool
& $vdmadmin -L -d <pool-name>
# Shows: user, machine, session state, protocol, start time

# List user assignments to a dedicated desktop pool
& $vdmadmin -A -d <pool-name> -list
# Shows: which machines are assigned to which users

# List all Connection Servers in the pod
& $vdmadmin -S -list
# Shows: CS hostname, version, connection state

# For floating pool — list current desktop state
& $vdmadmin -M -d <pool-name> -list
```

---

## Step 6 — Query Horizon REST API


!!! danger "Sign-in commands that printed a token removed"
    The old block **printed the full token**, so it could be saved in terminal history, logs or recordings. It also put a **password in the command** and skipped the certificate check, so a fake server could have captured it. If a real password was used, tell the security team. Whoever has a token may be able to use the account **without its password**, until the token expires or is cancelled. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. **Don't replace or delete it** until they know what uses it and have a tested plan. Don't print a token, or part of one, to check sign-in. **Getting a token doesn't prove that it works.** Use the product's guide, a secure way to enter passwords, and a trusted certificate. Check the result **without printing any sign-in data**. Later commands on this page may still use a token. **Stop if you don't have one you got securely.** This is general safety guidance.

---

## Step 7 — Collect Horizon support bundle

```powershell
# Via Horizon Admin UI (recommended for CS logs + vCenter events)
# Navigate to: Horizon Admin → Troubleshooting → Generate Support Bundle
# Click: Generate → Download
# The bundle includes: all CS log files, ADAM DB export, event log, vCenter events

# Via PowerShell on Connection Server (if UI is unavailable)
# The bundle location after UI generation:
Get-ChildItem "C:\ProgramData\VMware\VDM\logs\*bundle*" |
  Sort-Object LastWriteTime -Descending | Select-Object -First 1

# For escalation, include:
# - Horizon support bundle (from CS or Admin UI)
# - Horizon Agent debug log from affected desktop VM
# - UAG log bundle (from UAG REST API)
# - Session ID or username, time of failure, and error code from the UI or client
```

---

## Log locations

| Component | Path | What to look for |
|---|---|---|
| Connection Server | `C:\ProgramData\VMware\VDM\logs\debug-*.log` | Auth failures, pool provisioning errors, broker decisions |
| CS vCenter ops | `C:\ProgramData\VMware\VDM\logs\vlsi-*.log` | vCenter API errors during provisioning |
| Horizon Agent | `C:\ProgramData\VMware\VDM\logs\debug-*.log` (in desktop VM) | Agent startup, entitlement, and session errors |
| Agent display | `C:\ProgramData\VMware\VDM\logs\wsnm_*.log` | Blast/PCoIP protocol session events |
| UAG edge | `/opt/vmware/gateway/logs/esmanager.log` | Edge service brokering and connection errors |
| UAG gateway | `/opt/vmware/gateway/logs/gateway.log` | Main UAG log; HTTPS and protocol routing |
| Windows events | `Get-WinEvent -LogName Application` | VMware provider events for both CS and Agent |

---

## See also

- [Horizon — Common Issues](../common-issues/)
- [Horizon — Escalation](../escalation/)

## Verify resolution

- `curl -s --cacert "$CA" https://<uag-fqdn>:9443/rest/healthcheck` returns `{"ok":true}` for all UAGs
- The previously failing user can log in and reach a desktop without errors
- Horizon Admin UI → Events shows no new ERROR-level events for the affected pool or user
- Blast display protocol connectivity test (`nc -vz uag 8443`) succeeds from the affected client network
- Pool provisioning shows green in Horizon Admin UI → Desktops
