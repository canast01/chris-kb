---
tags:
  - servicenow
description: "Brings a new physical server, VM, or cloud instance into full production management — covering identity, networking, security, monitoring, backup, and..."
---
# System Onboarding Procedure

<div class="kb-summary">
Brings a new physical server, VM, or cloud instance into full production management — covering identity, networking, security, monitoring, backup, and documentation.

*Applies to: ServiceNow*
</div>

## Onboarding Stages

```d2
direction: down

a: "System provisioned" {shape: rectangle}
b: "Identity and network" {shape: rectangle}
c: "OS hardening" {shape: rectangle}
m: "Monitoring" {shape: rectangle}
k: "Backup\nand a test restore" {shape: rectangle}
r: "CMDB record\nand documentation" {shape: rectangle}
h: "Handover to the\napplication or operations team" {shape: rectangle}

a -> b
b -> c
c -> m
m -> k
k -> r
r -> h
```

## 2. OS Hardening and Security Baseline


!!! danger "Commands that could lock people out removed"
    The old block made security, service, SSH and firewall changes all at once. It turned off SSH password sign-ins and limited who could use SSH, **without first testing an allowed key**. It also changed the firewall's default to `drop` before adding SSH access. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the server and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. This is general safety guidance. It wasn't checked against a vendor guide.

```bash
# View or check only. Some commands only work on certain Linux versions
sudo sshd -t
sudo sshd -T
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --list-all
sudo ufw status verbose
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**To make SSH safer without locking people out:**

1. List everyone and everything that signs in, including automation, backups and emergency accounts. Keep the security requirements, and have a tested plan for undoing the change.
2. Keep a session open and test approved console access. **Change sign-in settings and firewall rules separately.**
3. Set up and test each approved key and group from a **separate** session, with existing access still working.
4. Get approval and change one test server first. Check the settings before you reload SSH. **Settings with no errors can still lock people out.**
5. After the change, open **new** sessions for each allowed account. Make sure blocked accounts can't sign in. Test automation, backups and emergency access before changing another server.
6. If anything fails, keep the working session open and use only the tested plan. **Don't leave weaker security in place without the security team's approval.**

**To change a firewall safely:**

1. List every needed connection with its owner. Include admin access, DNS, time, monitoring, backups and apps. Check IPv4 **and** IPv6.
2. Check which zone or profile each network connection uses, and find every existing rule. Save the settings.
3. Keep a session open, and test approved console access and the plan for undoing the change.
4. Get approval. On a test server, add the exact access rules **before** you block anything. Check that the rules are active, and test them from a **new** session.
5. Make the block rule a separate, approved change. Test access that should work **and** access that should be blocked. **Don't open SSH or remote desktop to every network.**
6. If anything is wrong, stop and use only the tested plan. Check that the rules are still right after the next approved restart.

**Test security settings, SELinux and each service separately.** Check every owner and everything that uses them before turning off a service.

### CyberArk PAM Registration

```yaml
CyberArk UI: Accounts → Safes → <Environment>-Safe → Add Account
  Account type: Linux / Windows
  Platform:     LinuxSSH / WinServerLocal
  Address:      <hostname>.example.com
  Username:     ansible / svc-admin
```

## 3. Monitoring and Logging

```bash
# Install Prometheus node_exporter
useradd -r -s /sbin/nologin node_exporter
curl -sL https://github.com/prometheus/node_exporter/releases/download/v1.8.0/node_exporter-1.8.0.linux-amd64.tar.gz \
  | tar xz -C /tmp/
install -m 755 /tmp/node_exporter-*/node_exporter /usr/local/bin/

cat > /etc/systemd/system/node_exporter.service <<EOF
[Unit]
Description=Prometheus Node Exporter
After=network.target
[Service]
User=node_exporter
ExecStart=/usr/local/bin/node_exporter
Restart=on-failure
[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable --now node_exporter
curl -s http://localhost:9100/metrics | head -3

# Log forwarding to central syslog
echo "*.* @syslog.example.com:514" >> /etc/rsyslog.conf
systemctl restart rsyslog

# Verify host visible in monitoring
curl -s "http://prometheus:9090/api/v1/query?query=up{instance='<hostname>:9100'}" \
  | python3 -c "import sys,json; r=json.load(sys.stdin)['data']['result']; print('UP' if r and r[0]['value'][1]=='1' else 'NOT VISIBLE')"
```


```text title="Expected output"
# node_exporter user created
# Download and extraction complete
# Binary installed to /usr/local/bin/node_exporter
# Service file created
# Systemd daemon reloaded
Created symlink /etc/systemd/system/multi-user.target.wants/node_exporter.service → /etc/systemd/system/node_exporter.service.
node_exporter.service enabled and started successfully.
# HELP node_cpu_seconds_total Seconds the cpus spent in each mode.
# TYPE node_cpu_seconds_total counter
node_cpu_seconds_total{cpu="0",mode="user"} 1247.89
# Syslog forwarding rule appended to rsyslog.conf
# Rsyslog service restarted
Redirecting to /bin/systemctl restart rsyslog.service
UP
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to localhost port 9100: Connection refused` | Wait 2–3 seconds after `systemctl enable --now node_exporter` for the service to start, then retry the curl command. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Verify Prometheus is running and accessible at `http://prometheus:9090`, and replace `<hostname>` with the actual node hostname (e.g., `web-server-01`). |
    | `useradd: user 'node_exporter' already exists` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |
## 4. Backup Configuration

```powershell
# Veeam — add to backup job
$job = Get-VBRJob -Name "Production Linux VMs"
$vm = Find-VBRViEntity -Name "<hostname>"
Add-VBRViJobObject -Job $job -Entities $vm

# Run first backup and verify
Start-VBRJob -Job $job
Get-VBRSession | Where-Object JobName -eq "Production Linux VMs" | Select-Object -Last 1
```

## 5. Ansible Inventory Registration

```bash
# Add to inventory
cat >> inventory/production/hosts.yml <<EOF
    <hostname>.example.com:
      ansible_host: <ip>
EOF

# Host-specific vars
mkdir -p inventory/production/host_vars/<hostname>.example.com/
cat > inventory/production/host_vars/<hostname>.example.com/main.yml <<EOF
environment: production
role: <app_role>
owner: <team>
EOF

# Verify connectivity
ansible <hostname>.example.com -i inventory/production/ -m ansible.builtin.ping
```


```text title="Expected output"
web-app-prod-01.example.com:
      ansible_host: 10.42.18.156
(no output — command completes silently)
(no output — command completes silently)
web-app-prod-01.example.com | SUCCESS => {
    "ansible_facts": {
        "discovered_interpreter_python": "/usr/bin/python3"
    },
    "changed": false,
    "ping": "pong"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `[WARNING]: Unable to parse <hostname>.example.com as an inventory source` | Replace `<hostname>` and `<ip>` placeholders with actual values before running the commands. |
    | `fatal: [web-app-prod-01.example.com]: UNREACHABLE! => {"msg": "Failed to connect to the host via ssh: Permission denied (publickey)."}` | Ensure the Ansible control node has SSH key-based authentication configured for the target host and the key is added to ssh-agent. |
    | `[ERROR]: inventory/production/hosts.yml is not a valid YAML file` | Verify YAML indentation is consistent (use spaces, not tabs) and that the hostname entry aligns with existing inventory structure. |
## 6. CMDB Entry

| Field | Value |
|---|---|
| Hostname | |
| FQDN | |
| IP Address | |
| Environment | Production / Staging / Dev |
| OS / Version | |
| CPU / Memory / Disk | |
| Hypervisor / Physical host | |
| Owner / Team | |
| Application | |
| Backup job | |
| Patch schedule | |
| DR tier | |
| CyberArk safe | |
| Date onboarded | |

## Onboarding Checklist

| Step | Status |
|---|---|
| Hostname and IP configured | ☐ |
| DNS A + PTR records created | ☐ |
| NTP synchronized | ☐ |
| Domain joined | ☐ |
| OS security baseline applied | ☐ |
| SSH hardened (key-only) | ☐ |
| Host firewall configured | ☐ |
| CyberArk account created | ☐ |
| Monitoring agent installed | ☐ |
| Host visible in monitoring | ☐ |
| Log forwarding configured | ☐ |
| Backup job includes host | ☐ |
| First backup successful | ☐ |
| Ansible inventory updated | ☐ |
| CMDB entry created | ☐ |
| Handover to app team complete | ☐ |
