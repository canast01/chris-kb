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

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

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
