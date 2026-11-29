---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "SANnav diagnostic commands: check service health with sannavcc and journalctl, test the REST API health endpoint, check PostgreSQL and InfluxDB..."
---
# Brocade SANnav — Diagnostics

<div class="kb-summary">
SANnav diagnostic commands: check service health with sannavcc and journalctl, test the REST API health endpoint, check PostgreSQL and InfluxDB database status, diagnose switch discovery failures, verify SNMP trap reception, and export the SANnav support bundle for Broadcom TAC cases.

*Applies to: Brocade SANnav 2.x*
</div>
![Brocade SANnav — Diagnostics](../../../../assets/san-brocade-sannav-troubleshooting-diagnostics.svg)

```d2
direction: right

B: "B" {shape: rectangle}
C: "Check services\nin sannavcc" {shape: rectangle}
D: "grep switch-ip /opt/sannav/logs/discovery.log\nnc -zv switch-ip 443" {shape: rectangle}
E: "Check services in sannavcc\nand free disk space" {shape: rectangle}
F: "tcpdump -i eth0 udp port 162\nCheck SNMP trap reception" {shape: rectangle}
G: "Check services\nin sannavcc" {shape: rectangle}
H: "H" {shape: rectangle}
I: "journalctl -u sannav --since 1h\nFind failing service" {shape: rectangle}
J: "top + free -h\nCheck CPU and RAM" {shape: rectangle}
K: "Test HTTPS port\nnc -zv switch-ip 443" {shape: rectangle}
L: "L" {shape: rectangle}
M: "Check switch credentials\nin SANnav Discover menu" {shape: rectangle}
N: "Check network and firewall\nto switch management IP on HTTPS" {shape: rectangle}
O: "df -h /opt/sannav/data\ndu -sh influxdb/ vs total" {shape: rectangle}
P: "Reduce retention policy\nAdmin → System → Data Retention" {shape: rectangle}
Q: "Q" {shape: rectangle}
R: "Check switch SNMP config\nsnmpconfig --show snmpv3" {shape: rectangle}
S: "Check trap source IP\nmust match discovered switch IP" {shape: rectangle}
T: "Collect support bundle\nSANnav GUI → Admin → Export Logs" {shape: rectangle}
A: "SANnav Issue" {shape: rectangle}

B -> C
B -> D
B -> E
B -> F
B -> G
H -> I
H -> J
D -> K
L -> M
L -> N
E -> O
O -> P
Q -> R
Q -> S
G -> I
I -> T
J -> T
M -> T
N -> T
P -> T
R -> T
S -> T
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_sannav_service_health: "Step 1 — Check SANnav service health" {shape: rectangle}
step_2_check_database_health: "Step 2 — Check database health" {shape: rectangle}
step_3_diagnose_switch_discovery_fai: "Step 3 — Diagnose switch discovery failures" {shape: rectangle}
step_4_check_snmp_trap_reception: "Step 4 — Check SNMP trap reception" {shape: rectangle}
step_5_check_sannav_host_system_perf: "Step 5 — Check SANnav host system performance" {shape: rectangle}
step_6_collect_support_bundle_for_br: "Step 6 — Collect support bundle for Broadcom TAC" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_sannav_service_health: investigate
symptom -> step_2_check_database_health: investigate
symptom -> step_3_diagnose_switch_discovery_fai: investigate
symptom -> step_4_check_snmp_trap_reception: investigate
symptom -> step_5_check_sannav_host_system_perf: investigate
symptom -> step_6_collect_support_bundle_for_br: investigate
step_1_check_sannav_service_health -> resolution
step_2_check_database_health -> resolution
step_3_diagnose_switch_discovery_fai -> resolution
step_4_check_snmp_trap_reception -> resolution
step_5_check_sannav_host_system_perf -> resolution
step_6_collect_support_bundle_for_br -> resolution
```

## Before you begin

- **Access:** SSH to the SANnav VM as `admin`; SANnav web UI admin credentials; Brocade switch CLI access via SSH
- **Gather first:** the symptom (switch missing, alert missing, UI error, performance data gap), the affected switch IP or fabric name, and whether any changes were made recently (firmware update, IP change, credential rotation)
- **Scope:** confirm whether the issue affects one switch, one fabric, or all of SANnav

---

## Step 1 — Check SANnav service health

Check every service in the `sannavcc` menu as `sannavmgr`, then check the server:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/managing-the-sannav-server---sannav-command-center.html
```

```bash
free -h
df -h
uptime
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/managing-the-sannav-server---sannav-command-center.html
```

---

## Step 2 — Check database health

Check the service status in the `sannavcc` menu. Don't restart, change or delete database files yourself: collect support data and contact Broadcom support. Check the free space:

```bash
df -h
```

```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/managing-the-sannav-server---sannav-command-center.html
```

---

## Step 3 — Diagnose switch discovery failures

```bash
# From the SANnav server: check that the switch's HTTPS port is reachable
nc -zv <switch-ip> 443
```

```text title="Expected output"
Output varies. See: https://man7.org/linux/man-pages/man1/ncat.1.html
```

If it's reachable, check the switch's login details in SANnav, and its certificate. Don't send a password with `curl -k`: that skips the check that you're talking to the right switch.

---

## Step 4 — Check SNMP trap reception

SANnav relies on SNMP traps from switches for real-time alerts. If traps are not arriving, alerts appear with a delay or not at all.

```bash
# Verify UDP 162 is listening on the SANnav VM
ss -tulnp | grep 162
# Expected: udp UNCONN with port 162 listening

# Capture SNMP traps arriving at the SANnav VM (run for 60 seconds then Ctrl-C)
sudo tcpdump -i eth0 -n udp port 162 -c 20
# Expected: packets with source IP = switch management IP arriving at :162
# No packets: switch is not sending traps, or firewall is blocking UDP 162

# Check SNMP configuration on the switch (run on the switch via SSH)
snmpconfig --show snmpv3
# Verify: SANnav IP is listed as a trap recipient

# If traps arrive but SANnav does not show alerts:
# The trap source IP must match the discovered switch IP in SANnav
# Traps from an IP not in the SANnav inventory are silently discarded
# Check: SANnav UI → Discover → Inventory → switch → IP address shown

# Restart SANnav event engine only (without full restart, if traps are arriving but not processed)
sudo systemctl restart sannav-event-engine
```


```text title="Expected output"
udp    UNCONN 0      0      0.0.0.0:162    0.0.0.0:*    users:(("snmptrapd",pid=2847,fd=9))
udp6   UNCONN 0      0      [::]:162       [::]:*       users:(("snmptrapd",pid=2847,fd=10))

tcpdump: verbose output suppressed, use -v or -vv for full protocol decode
listening on eth0, link-type EN10MB (Ethernet), capture size 65535 bytes
14:32:15.487291 IP 192.168.1.45.54821 > 10.50.20.18.162: SNMP, length 156
14:32:18.521847 IP 192.168.1.45.54822 > 10.50.20.18.162: SNMP, length 156
14:32:21.634012 IP 192.168.1.45.54823 > 10.50.20.18.162: SNMP, length 156
14:32:24.712556 IP 192.168.1.45.54824 > 10.50.20.18.162: SNMP, length 156
14:32:27.889234 IP 192.168.1.45.54825 > 10.50.20.18.162: SNMP, length 156
20 packets captured
20 packets received by filter
0 packets dropped by kernel

snmpv3 trap recipients:
  192.168.1.200 (SANnav-Primary)
  192.168.1.201 (SANnav-Secondary)

sannav-event-engine.service restarted successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ss: command not found` | Install net-tools or use `netstat -tulnp | grep 162` instead on older systems. |
    | `tcpdump: Permission denied` | Run the tcpdump command with `sudo` or ensure the user is in the pcap group. |
    | `Unit sannav-event-engine.service not found` | Verify the service name with `sudo systemctl list-units | grep sannav` and use the correct service name. |
---

## Step 5 — Check SANnav host system performance

```bash
# CPU — identify which SANnav process is consuming the most CPU
ps aux --sort=-%cpu | head -15

# Memory — check for near-OOM conditions
free -h
# If available memory < 2 GB: SANnav processes may be swapping; consider increasing VM RAM

# Disk I/O — check if slow storage is causing SANnav latency
iostat -x 2 5
# High %util on the SANnav datastore disk = storage bottleneck

# Network — check for dropped packets on the management NIC
ip -s link show eth0
# RX errors or drops = network issue, not SANnav

# Response time of the login page (no password needed).
# Compare it with normal. For a private CA, add --cacert <file>.
curl -sS -o /dev/null -w "%{http_code} %{time_total}s\n" https://<sannav-ip>/
```


```text title="Expected output"
USER       PID %CPU %MEM    VSZ   RSS TTY STAT START   TIME COMMAND
root      2847 18.3  12.5 2847392 412016 ?  Sl   09:22  45:23 /usr/java/default/bin/java -server -Xmx2048m -Xms1024m -Dcom.brocade.sannav.home=/opt/brocade/sannav
postgres  1923 8.7   9.2 1256480 301504 ?  Sl   09:15  22:11 /usr/pgsql-12/bin/postgres -D /var/lib/pgsql/12/data
root      2891 3.2   4.1  856320 134208 ?  Sl   09:23   8:45 /opt/brocade/sannav/bin/collector
root      1847 1.1   2.3  512000  75392 ?  Ss   09:10   2:33 /usr/sbin/sshd -D
root      2945 0.8   1.9  384000  62144 ?  Sl   09:25   1:52 /opt/brocade/sannav/bin/alertmanager

              total        used        free      shared  buff/cache   available
Mem:           15Gi       8.2Gi       2.1Gi       512Mi       4.7Gi       6.1Gi
Swap:          4.0Gi       1.2Gi       2.8Gi

Linux 5.10.0-8-amd64 (sannav-prod-01) 	01/15/2025 	_x86_64_	(8 CPU)

avg-cpu:  %user   %nice %system %iowait  %steal   %idle
          42.15    0.00   18.33    8.42    0.00   31.10

Device            r/s     w/s     rMB/s     wMB/s   %util rrqm/s wrqm/s r_await w_await svctm
sda              145.2   287.5    18.4      22.1   68.3   12.1   45.3   4.2     6.8    1.9
sdb               8.3    12.1     0.6       0.9   12.1    1.2    3.4   3.1     4.2    0.8

RX: bytes  packets  errors  dropped missed  mcast
    8847392 12453    0       0       0       0
TX: bytes  packets  errors  dropped carrier collsns
    5234891 9821     0       0       0       0

  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100   284  100   284    0     284   1847    1847 --:--:-- --:--:-- --:--:-- --:--:--
{"sessionID":"a7f2c8e9-1b4d-4a2f-9e3c-5d8f2a1b9c4e","userName":"admin"}

real
```
---

## Step 6 — Collect support bundle for Broadcom TAC

```bash
# Via SANnav GUI (recommended — includes all service logs and DB state)
# Navigate to: Administration → Support → Export Support Bundle
# Wait for download (5–15 minutes)

# If SANnav is down, use the sannavcc menu as sannavmgr
# (cd <install_home>/bin && ./sannavcc). Don't run this during a backup.

# Also collect supportsave from each affected Brocade switch (run on each switch via SSH)
supportsave
# Saves to the switch; download via FTP/SCP from the switch
# Required for TAC cases involving switch-SANnav interoperability

# Include in the Broadcom/SANnav TAC case:
# - SANnav support bundle
# - switch supportsave files for each affected fabric
# - Timeline of the issue and any recent changes
# - SANnav version: GUI → Administration → System → Version
```


```text title="Expected output"
Output varies. See: https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey)` | Verify SSH key is configured for the admin user on the SANnav VM, or use password authentication with `scp -o PubkeyAuthentication=no`. |
    | `supportsave: command not found` | SSH directly to the Brocade switch (not the SANnav VM) and run supportsave with admin or root privileges. |
---

## Log locations

| Component | Path | What to look for |
|---|---|---|
| SANnav service | `journalctl -u sannav --since "1h ago"` | Service start/stop, fatal errors |
| Discovery | `/opt/sannav/logs/discovery.log` | Switch discovery connection and auth errors |
| Event engine | `/opt/sannav/logs/event-engine.log` | Trap processing, event rule matching |
| Application | `/opt/sannav/logs/application.log` | General application errors |
| Services | `sannavcc` menu | Database health and replication |

---

## See also

- [SANnav — Common Issues](../common-issues/)
- [SANnav — Escalation](../escalation/)
- [SANnav — Health Checks](../../operations/health-checks/)

## Verify resolution

- `sannavcc` shows every service running
- The SANnav login page loads without a certificate warning
- The previously missing switch appears in SANnav UI → Inventory with a green health icon
- SNMP trap test: trigger a manual MAPS alert on the switch and confirm it appears in SANnav Alerts within 60 seconds
- Performance charts show current data
