---
tags:
  - pure
description: "Alerts reference covering Viewing Alerts in Pure1, Alerts via CLI, Alerts via Pure1 API, Alert Severity Definitions, Common Alert Types and 2 more..."
---
# Pure1 — Alerts

<div class="kb-summary">
Alerts reference covering Viewing Alerts in Pure1, Alerts via CLI, Alerts via Pure1 API, Alert Severity Definitions, Common Alert Types and 2 more sections.

*Applies to: Pure1*
</div>

```d2
direction: down

alert_severity_definitions: "Alert Severity Definitions" {shape: rectangle}
common_alert_types: "Common Alert Types" {shape: rectangle}
alert_notification_configuration: "Alert Notification Configuration" {shape: rectangle}
alert_integration_with_prometheus: "Alert Integration with Prometheus" {shape: rectangle}

alert_severity_definitions -> common_alert_types: uses
common_alert_types -> alert_notification_configuration: uses
alert_notification_configuration -> alert_integration_with_prometheus: uses
```

## Alert Severity Definitions

| Severity | Meaning | Response |
|---|---|---|
| **Info** | Informational — no immediate action needed | Review at next check |
| **Warning** | Degraded state or approaching threshold | Investigate within 24h |
| **Error** | Service or hardware impact; data protection at risk | Investigate immediately |
| **Critical** | Data loss risk or complete component failure | Escalate immediately |

## Common Alert Types

| Alert | Severity | What it means | Action |
|---|---|---|---|
| `hardware` — drive failed | Error | Physical drive failure | Open Pure support case — covered by Evergreen |
| `hardware` — controller offline | Critical | Controller failure | Open Priority support case immediately |
| `array` — space above 80% | Error | Array approaching capacity | Review snapshots; plan expansion |
| `replication` — lag | Warning | Replication behind RPO target | Check network; investigate source/target load |
| `volume` — almost full | Warning | Thin-provisioned volume near limit | Extend volume or reduce data |
| `phonehome` — disconnected | Warning | Array cannot reach Pure cloud | Check firewall; test outbound TCP 443 |
| `network` — interface down | Error | FC or iSCSI port down | Check cable, switch port, SFP |

## Alert Notification Configuration

### Email

```text
Pure1 → Administration → Notification → Email
Add individual or distribution list email addresses
```

### SNMP Traps

```bash
Array CLI:
puresnmp list          # show current SNMP config
puresnmp set --manager <nms-ip> --community <community>
puresnmp enable

# Import Pure Storage MIB for alert descriptions:
# PURESTORAGE-FA-MIB.txt — available on Pure support portal
```


```text title="Expected output"
SNMP Configuration:
  Manager IP: 0.0.0.0
  Community: public
  Trap Port: 162
  Engine ID: 800007E5-7D8B-4F2C-A1B3-9E2C1F4A6D8C
  Status: disabled

SNMP manager added: 203.0.113.45
Community string set to: monitoring_ro
SNMP service enabled
SNMP service started successfully
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `puresnmp: command not found` | Ensure you are logged into the Pure array CLI (SSH to management IP) or use the full path `/opt/purity/bin/puresnmp`. |
    | `Error: Invalid IP address format for manager` | Verify the manager IP is a valid IPv4 address (e.g., 203.0.113.45, not a hostname). |
    | `Error: SNMP service failed to start - port 162 already in use` | Check if another SNMP daemon is running with `netstat -tulpn | grep 162` and stop it before enabling. |
### Syslog

```bash
# FlashArray
puresyslog list
puresyslog add --address <syslog-ip> --port 514 --protocol udp

# Alerts appear as syslog messages with facility local7
# Format: <severity> <timestamp> <array> <alert-summary>
```


```text title="Expected output"
Syslog Servers
Name      Address         Port  Protocol  Facility
syslog-1  192.168.1.50    514   udp      local7
syslog-2  10.20.30.40     514   tcp      local7

Syslog server 192.168.1.100:514 added
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid address format` | Verify the syslog server IP address is valid and reachable from the array management network. |
    | `Error: Connection refused on <syslog-ip>:514` | Ensure the syslog daemon is running on the target server and the firewall permits UDP/TCP port 514 from the array. |
    | `Error: Duplicate syslog server entry` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |
### Webhooks (FlashArray 6.3+)

```text
Array UI → Settings → Notification → Webhooks → Add Webhook
URL: https://your-endpoint/pure-webhook
Events: hardware, capacity, replication, network
```

## Alert Integration with Prometheus

Use the `pure-fa-om` Prometheus exporter:

```yaml
# prometheus.yml
scrape_configs:
  - job_name: pure_flasharray
    static_configs:
      - targets: ['<flasharray-ip>']
    metrics_path: /metrics
    params:
      endpoint: ['<flasharray-ip>']
    relabel_configs:
      - target_label: __address__
        replacement: <pure-exporter-host>:9490

# Alert rule example
groups:
  - name: pure
    rules:
      - alert: PureArrayCapacityCritical
        expr: pure_array_space_used_bytes / pure_array_capacity_bytes > 0.85
        labels:
          severity: critical
        annotations:
          summary: "Pure array {{ $labels.array_name }} above 85% capacity"
```
