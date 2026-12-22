---
tags:
  - servicenow
description: "Structured validation procedure to confirm system health and application functionality after any upgrade, patch, or configuration change. Complete within..."
---
# Post-Upgrade Validation

<div class="kb-summary">
Structured validation procedure to confirm system health and application functionality after any upgrade, patch, or configuration change. Complete within the maintenance window before declaring success.

*Applies to: ServiceNow*
</div>

## Validation Flow

```d2
direction: down

done: "Upgrade finished" {shape: rectangle}
checks: "Check the platform, services, application,\nmonitoring and performance" {shape: rectangle}
pass: "Did every check pass?" {shape: diamond}
keep: "Record the results\nKeep snapshots until their owners approve removal" {shape: rectangle}
stop: "Stop making changes\nProtect the current data and get help" {shape: rectangle}

done -> checks -> pass
pass -> keep: "Yes"
pass -> stop: "No or not sure"
```

*This is a general safety rule, not a vendor procedure. Passing checks isn't a reason to remove a snapshot straight away.*

### VMware ESXi

```bash
# Host health
esxcli system health status get
vim-cmd hostsvc/hostsummary | grep -E "powerState|connectionState"

# Confirm expected version
vmware -v
esxcli system version get

# All VMs running (check no VMs failed to power on after host reboot)
vim-cmd vmsvc/getallvms | wc -l
esxcli vm process list | wc -l

# Storage paths healthy
esxcli storage core path list | grep -c "Active (I/O)"
esxcli storage core path list | grep "Dead\|Standby" | wc -l
```

## 2. Service Health

```bash
# Linux — check all expected services are running
for svc in nginx postgresql haproxy; do
  systemctl is-active $svc && echo "$svc: OK" || echo "$svc: FAILED"
done

# Generic — check listening ports
ss -tlnp | grep -E "80|443|5432|6379|9200"
netstat -tulnp

# Windows — check services
Get-Service | Where-Object {$_.StartType -eq 'Automatic' -and $_.Status -ne 'Running'}
```

| Service | Expected Port | Check Command | Status |
|---|---|---|---|
| Web / App | 443, 80 | `curl -s https://localhost/health` | ☐ |
| Database | 5432 / 1433 | `pg_isready` / `sqlcmd -Q "SELECT 1"` | ☐ |
| Monitoring agent | 9100 / 12489 | `systemctl is-active node_exporter` | ☐ |
| Backup agent | varies | Check Veeam/Commvault agent status | ☐ |

## 3. Application Health

```bash
# Uses the system's trusted CAs. Never skip the certificate check with -k
# HTTP health endpoint
curl -s https://<app-url>/health | python3 -m json.tool

# Check response time (< 2s expected)
curl -s -o /dev/null -w "%{time_total}" https://<app-url>/

# Database connectivity from app
psql -h <db-host> -U appuser -d appdb -c "SELECT version();"

# Check application logs for errors post-upgrade
journalctl -u myapp --since "1 hour ago" | grep -iE "error|exception|fatal"
tail -200 /var/log/myapp/app.log | grep -iE "error|exception"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## 4. Monitoring Validation

```bash
# Confirm no new alerts fired post-upgrade
# Check Prometheus alerts
curl -s http://prometheus:9090/api/v1/alerts | \
  python3 -c "import sys,json; [print(a['labels']['alertname']) for a in json.load(sys.stdin)['data']['alerts'] if a['state']=='firing']"

# Confirm metrics are flowing (not stale)
curl -s http://prometheus:9090/api/v1/query?query=up | \
  python3 -m json.tool | grep '"value"'

# Check node_exporter last scrape
curl -s http://<host>:9100/metrics | grep "node_time_seconds"
```

## 5. Performance Baseline Comparison

```bash
# Uses the system's trusted CAs. Never skip the certificate check with -k
# CPU — compare to pre-upgrade baseline
mpstat 1 10 | tail -1

# Memory
free -h

# Disk I/O
iostat -x 1 5 | tail -10

# Network
sar -n DEV 1 5 | grep -v lo

# Application response time (compare to pre-upgrade SLA)
for i in {1..10}; do
  curl -s -o /dev/null -w "%{time_total}\n" https://<app-url>/
done | awk '{sum+=$1; count++} END {printf "Avg: %.3fs\n", sum/count}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## 6. Replication and Data Integrity

```bash
# VMware vSphere Replication / SRM
Get-SpbmReplicationGroup | Select-Object Name, State, RPO, LatestRpo

# NetApp SnapMirror
snapmirror show -destination-path <svm:vol> -fields state,lag-time

# Dell RecoverPoint
# Check via UNISPHERE: verify consistency groups healthy, lag within SLA

# Database replication
# PostgreSQL streaming replication
psql -c "SELECT client_addr, state, sent_lsn, replay_lsn, write_lag, flush_lag FROM pg_stat_replication;"
```

## 7. Post-Upgrade Cleanup


!!! danger "Snapshot delete command removed"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.

```bash
# Remove temp files
rm -f /tmp/upgrade-*.log /tmp/pre-upgrade-backup-*.tar.gz

# Update CMDB / inventory
# → Update firmware/OS version in asset management system

# Close change ticket
# → Set status to "Implemented" with validation notes
```

## Validation Sign-Off

| Check | Result | Notes |
|---|---|---|
| Platform health (OS/HW) | ☐ Pass / ☐ Fail | |
| All services running | ☐ Pass / ☐ Fail | |
| Application responding | ☐ Pass / ☐ Fail | |
| No new monitoring alerts | ☐ Pass / ☐ Fail | |
| Performance within baseline | ☐ Pass / ☐ Fail | |
| Replication healthy | ☐ Pass / ☐ Fail | |
| Snapshot removed | ☐ Done / ☐ Pending | Remove within 48h |
| CMDB updated | ☐ Done | |
| Change ticket closed | ☐ Done | |
| **Overall outcome** | ☐ **Success** / ☐ **Rolled back** | |
