---
tags:
  - networking
description: "Syslog and Centralized Logging reference covering Syslog Service Health, Configure rsyslog to Forward to Central Collector, journald to Syslog Bridge..."
---
# Syslog and Centralized Logging

<div class="kb-summary">
Syslog and Centralized Logging reference covering Syslog Service Health, Configure rsyslog to Forward to Central Collector, journald to Syslog Bridge, Windows Event Forwarding, Syslog Severity Levels (RFC 5424) and 2 more sections.
</div>

```bash
# Apply after editing
systemctl restart rsyslog

# Test
logger -t TEST "Forwarding test from $(hostname)"
```

```d2
direction: down

journald_to_syslog_bridge: "journald to Syslog Bridge" {shape: rectangle}
windows_event_forwarding: "Windows Event Forwarding" {shape: rectangle}
syslog_severity_levels_rfc_5424: "Syslog Severity Levels (RFC 5424)" {shape: rectangle}
querying_logs: "Querying Logs" {shape: rectangle}
troubleshooting_logs_not_arriving: "Troubleshooting — Logs Not Arriving" {shape: rectangle}

journald_to_syslog_bridge -> windows_event_forwarding: uses
windows_event_forwarding -> syslog_severity_levels_rfc_5424: uses
syslog_severity_levels_rfc_5424 -> querying_logs: uses
querying_logs -> troubleshooting_logs_not_arriving: uses
```

## journald to Syslog Bridge

```bash
# Forward journald to rsyslog (already default on most distros)
# /etc/systemd/journald.conf:
# ForwardToSyslog=yes

# Verify journal disk usage
journalctl --disk-usage

# Vacuum old entries
journalctl --vacuum-time=30d
journalctl --vacuum-size=2G
```

## Windows Event Forwarding

```powershell
# Configure Windows Event Collector
winrm quickconfig

# Subscription on collector (WEF)
wecutil cs subscription.xml

# View forwarded events
Get-WinEvent -LogName ForwardedEvents -MaxEvents 20
```

## Syslog Severity Levels (RFC 5424)

| Level | Code | Meaning |
|---|---|---|
| Emergency | 0 | System unusable |
| Alert | 1 | Immediate action required |
| Critical | 2 | Critical condition |
| Error | 3 | Error condition |
| Warning | 4 | Warning condition |
| Notice | 5 | Normal but significant |
| Informational | 6 | Informational |
| Debug | 7 | Debug messages |

Filter to errors and above: `*.err` or severity ≤ 3.

## Querying Logs

**Linux — journalctl:**
```bash
# Filter by unit
journalctl -u nginx -n 100 --no-pager

# Filter by priority
journalctl -p err -b --no-pager

# Filter by time
journalctl --since "2026-05-01 08:00:00" --until "2026-05-01 10:00:00"

# Follow live
journalctl -f -u <service>
```

**Graylog / Splunk search examples:**
```bash
# Graylog GELF query
source:<hostname> AND level:<4 AND facility:daemon

# Splunk SPL
index=infra host=<hostname> sourcetype=syslog level=error | timechart count by host
```

## Troubleshooting — Logs Not Arriving

| Symptom | Check | Action |
|---|---|---|
| No logs from host | rsyslog running? | `systemctl start rsyslog` |
| Logs stopped mid-stream | Disk full on collector? | `df -h /var/log` — rotate or expand |
| Time mismatch in logs | NTP sync? | `timedatectl status`; fix NTP |
| TLS forwarding fails | Cert expired / CA mismatch | Check cert chain; renew |
| UDP packets dropped | Firewall rule | Open UDP/514 or switch to TCP |
