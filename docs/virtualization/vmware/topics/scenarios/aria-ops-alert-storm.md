---
tags:
  - scenarios
  - vmware
description: "An alert storm is when Aria Operations fires dozens or hundreds of alerts in a short window, typically triggered by a single root cause that cascades..."
---
# Aria Ops Alert Storm

<div class="kb-summary">
An alert storm is when Aria Operations fires dozens or hundreds of alerts in a short window, typically
triggered by a single root cause that cascades across child objects. Treating each alert individually
misses the real cause. This scenario walks through grouping, correlating, and resolving the storm at
source — then tuning alert definitions to prevent recurrence.

*Applies to: vSphere 7.x / 8.x*
</div>

```vegalite
{
  "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
  "title": {
    "text": "Aria Ops Alert Storm \u2014 Thresholds",
    "fontSize": 13,
    "fontWeight": "normal"
  },
  "width": 480,
  "height": {
    "step": 26
  },
  "data": {
    "values": [
      {
        "metric": "CPU ready high",
        "zone": "Safe",
        "val": 5
      },
      {
        "metric": "CPU ready high",
        "zone": "Alert",
        "val": 95
      },
      {
        "metric": "Network dropped packets",
        "zone": "Safe",
        "val": 0
      },
      {
        "metric": "Network dropped packets",
        "zone": "Alert",
        "val": 100
      }
    ]
  },
  "mark": {
    "type": "bar",
    "cornerRadiusEnd": 3
  },
  "encoding": {
    "y": {
      "field": "metric",
      "type": "nominal",
      "axis": {
        "title": null,
        "labelLimit": 200
      },
      "sort": null
    },
    "x": {
      "field": "val",
      "type": "quantitative",
      "stack": "normalize",
      "axis": {
        "title": "Threshold boundary",
        "format": ".0%"
      }
    },
    "color": {
      "field": "zone",
      "type": "nominal",
      "scale": {
        "domain": [
          "Safe",
          "Alert"
        ],
        "range": [
          "#15803d",
          "#dc2626"
        ]
      },
      "legend": {
        "title": "Zone"
      }
    },
    "order": {
      "field": "zone",
      "sort": [
        "Safe",
        "Alert"
      ]
    },
    "tooltip": [
      {
        "field": "metric",
        "type": "nominal",
        "title": "Metric"
      },
      {
        "field": "zone",
        "type": "nominal",
        "title": "Zone"
      },
      {
        "field": "val",
        "type": "quantitative",
        "title": "Segment %",
        "format": ".0f"
      }
    ]
  }
}
```

## Products Involved

| Product | Role in This Scenario |
|---|---|
| Aria Operations | Alert engine, symptom definitions, Relationship view, alert cancellation and suppression |
| Aria Operations for Logs | Log correlation against the alert timestamp; surfaces the originating event |
| vCenter | Object inventory; host and VM state visible during the storm |
| NSX | Source of network alerts if east-west congestion or edge failure is the root cause |

---

## 1. Triage by Root Cause — Sort by Triggered Time

Open Aria Operations → **Alerts** → sort by **Triggered Time** ascending to identify the incident start timestamp.

Look for: a cluster of alerts starting within a 30-second window — every alert after that point is likely a cascade. Check which object type carries the first alert; if it is a host, all subsequent VM alerts on that host are children.

---

## 2. Group by Object Type

Examine which object types are carrying the bulk of alerts:

| Majority of alerts on | Likely root cause |
|---|---|
| Hosts in one cluster | Host failure, NTP drift, or network partition affecting the cluster |
| All VMs across multiple hosts | vSAN degradation or a shared storage event |
| VMs on one host only | That specific host has a problem (CPU, memory, or NIC) |
| Mixed host + VM alerts | Cascading from a network event — check NSX edge and BGP |

---

## 3. Use the Relationship View to Find the Parent Object

Select the earliest-alerting host or cluster in Aria Operations → **Relationships** to surface the cascade visually.

```bash
CA=/path/to/ariaops-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Aria Ops REST API — get all active critical alerts sorted by start time
curl -s --cacert "$CA" -X GET \
  "https://ariaops.domain.local/suite-api/api/alerts?alertStatus=ACTIVE&alertCriticality=CRITICAL" \
  -H "Authorization: Bearer <token>" \
  | jq '.alerts | sort_by(.startTimeEpoch) | .[] | {name: .name, object: .resourceId, time: .startTimeEpoch}'
```


```text title="Expected output"
{
  "name": "vSAN Disk Group Health Degraded",
  "object": "urn:vmomi:InventoryItem:domain-c23:DOMAIN\\ClusterA",
  "time": 1699564800
}
{
  "name": "ESXi Host Memory Pressure Critical",
  "object": "urn:vmomi:InventoryItem:host-45:DOMAIN\\esx-prod-02.domain.local",
  "time": 1699568400
}
{
  "name": "VM CPU Ready Time Exceeds Threshold",
  "object": "urn:vmomi:InventoryItem:vm-156:DOMAIN\\prod-db-vm-01",
  "time": 1699572000
}
{
  "name": "Datastore Latency High",
  "object": "urn:vmomi:InventoryItem:datastore-89:DOMAIN\\ds-tier1-ssd",
  "time": 1699575600
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index string with string "alerts"` | Verify the API response is valid JSON and the bearer token is not expired; test with `curl -s --cacert "$CA" ... | jq '.'` to inspect raw response. |
    | `curl: (401) Unauthorized` | Regenerate the bearer token in Aria Ops UI (Administration > API Tokens) and ensure it has alert read permissions. |
```bash
CA=/path/to/ariaops-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Get alerts for a specific resource (cluster or host)
curl -s --cacert "$CA" -X GET \
  "https://ariaops.domain.local/suite-api/api/alerts?resourceId=<resource-uuid>&alertStatus=ACTIVE" \
  -H "Authorization: Bearer <token>" \
  | jq '.alerts[] | {name: .name, criticality: .alertLevel, time: .startTimeEpoch}'
```


```text title="Expected output"
{
  "name": "CPU Usage High",
  "criticality": "CRITICAL",
  "time": 1699564800000
}
{
  "name": "Memory Pressure",
  "criticality": "WARNING",
  "time": 1699548400000
}
{
  "name": "Disk I/O Latency",
  "criticality": "CRITICAL",
  "time": 1699532000000
}
{
  "name": "vSAN Disk Group Degraded",
  "criticality": "IMMEDIATE",
  "time": 1699515600000
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid numeric literal at line 1 column 7` | Ensure the API response is valid JSON by checking the token is not expired and the resourceId UUID format is correct. |
    | `curl: (401) Unauthorized` | Verify the Bearer token is valid and not expired by requesting a fresh token from the authentication endpoint. |
---

## 4. Identify Common Root Causes

These four events produce the most frequent alert storms in VMware environments — confirm in the source shown:

| Root cause | Signature in alert list | Where to confirm |
|---|---|---|
| Host failure | All VM alerts on one host, host shows HA event | vCenter → Events on the host |
| vSAN degradation | All VM storage latency alerts across a cluster | vCenter → vSAN → Skyline Health |
| Network congestion | East-west latency alerts on many VMs | NSX Manager → T0/T1 → BGP, edge health |
| NTP drift | Certificate errors, SSO failures, cross-product auth alerts | ESXi shell: `ntpq -pn` |

---

## 5. Cancel vs Suppress — Do the Right Thing

Choose the correct action once the root cause is confirmed:

- **Cancel** — marks alerts resolved; use when the fix is underway. Alerts will not re-fire once the condition clears.
- **Suppress** — silences without resolving; use only for planned maintenance windows.

To cancel: Aria Operations → **Alerts** → filter to the affected cluster → select all → **Cancel** → add the incident ticket number.

---

## 6. Correlate with Aria Operations for Logs

If the root cause is not obvious from alerts, open any storm alert → **Details** → **Related Logs** to query Aria Logs within ±5 minutes of the trigger time.

Look for: `WARN` or `ERROR` entries that predate the first alert by 30–120 seconds — the event just before the first alert is the originating cause.

```bash
CA=/path/to/arialogs-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Aria Logs REST API — query logs for a specific host around the incident time
# epoch_start and epoch_end in milliseconds
curl -s --cacert "$CA" -X POST \
  "https://arialogs.domain.local/api/v1/events/query" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "constraints": [
      {"name": "hostname", "operator": "CONTAINS", "value": "esxi-host-01"},
      {"name": "text", "operator": "CONTAINS", "value": "ERROR"}
    ],
    "startTimeMillis": 1700000000000,
    "endTimeMillis": 1700000300000
  }' | jq '.events[] | {timestamp: .timestamp, text: .text}'
```


```text title="Expected output"
{
  "timestamp": 1700000045123,
  "text": "ERROR: Unable to allocate memory for VM esxi-host-01.domain.local"
}
{
  "timestamp": 1700000087456,
  "text": "ERROR: vSAN disk group degraded on esxi-host-01"
}
{
  "timestamp": 1700000156789,
  "text": "ERROR: Network connectivity lost to esxi-host-01 management interface"
}
{
  "timestamp": 1700000234012,
  "text": "ERROR: Storage I/O latency threshold exceeded on esxi-host-01"
}
{
  "timestamp": 1700000298345,
  "text": "ERROR: Host esxi-host-01 entered maintenance mode unexpectedly"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index string with string "timestamp"` | Ensure the API response contains a valid `.events` array; check the token is valid and the query constraints match the Aria Logs schema by testing with `| jq '.'` first. |
    | `curl: (401) Unauthorized` | Verify the Bearer token is current and has permissions to query the Aria Logs API; regenerate the token in the Aria Logs UI if expired. |
---

## 7. Tune Noisy Alert Definitions After the Storm

After the incident, find the definition with the highest trigger count: Aria Operations → **Alerts** → **Configuration** → **Alert Definitions** → edit symptom thresholds.

| Alert type | Default threshold | Suggested production tuning |
|---|---|---|
| CPU ready high | > 5% for 1 min | > 10% for 5 min |
| Memory balloon active | Any balloon detected | > 100 MB sustained for 10 min |
| vSAN read/write latency | > 10 ms | > 20 ms for 5 min |
| Disk read latency | > 20 ms | > 30 ms for 3 min |
| Network dropped packets | > 0% | > 0.1% for 2 min |

Avoid tuning thresholds so aggressively that real problems go undetected. The goal is
signal-to-noise improvement, not permanent suppression.

---

## Common Mistakes

- **Cancelling alerts without identifying the root cause.** If the underlying condition persists, the
  alerts will re-fire within minutes. Always confirm the cause before cancelling.
- **Using Suppress on production objects indefinitely.** Suppress is a temporary tool for maintenance
  windows. Leaving it in place masks real future incidents on the same object.
- **Treating each alert as a separate incident.** An alert storm is one incident. Open one ticket,
  identify one root cause. Working each alert in isolation wastes time and misses the pattern.
- **Tuning thresholds too aggressively.** Raising every threshold by 2× after a noisy event means a
  future real problem may not alert until it is already critical.

---

## Key Terms

| Term | Definition |
|---|---|
| Aria Operations | VMware observability platform — collects metrics from vSphere, NSX, and storage; evaluates symptom definitions to generate alerts |
| Symptom definition | A threshold or condition rule in Aria Operations that, when triggered, contributes to an alert firing (e.g., CPU ready > 10% for 5 min) |
| Alert definition | A named rule in Aria Operations combining one or more symptom definitions; the unit shown in the Alerts list |
| Alert criticality | Severity level assigned to an alert — Critical, Warning, Immediate, or Information; determines colour and sort order in the Alerts view |
| Object relationship | Parent-child link between monitored objects (e.g., cluster → host → VM); used in the Relationship view to trace cascade origin |
| Aria Logs (Aria Operations for Logs) | VMware log analytics product — ingests syslog and structured events; integrated with Aria Operations via the Related Logs pane |
| IPFIX | IP Flow Information Export — a network flow protocol; Aria Logs can ingest IPFIX records from NSX to correlate network events with alert storms |
| Root cause | The single originating event that triggered all subsequent cascade alerts; identified by sorting alerts by Triggered Time ascending |
| Cascading alert | A secondary alert fired because a parent object's failure propagated to child objects (e.g., host failure → all VMs on that host alert) |
| REST API bearer token | Short-lived token returned by the Aria Operations `/suite-api/api/auth/token/acquire` endpoint; passed as `Authorization: Bearer <token>` on all subsequent API calls |
| Cancel (alert action) | Marks an active alert as resolved in Aria Operations; used when the underlying condition has been fixed or the root cause is confirmed |
| Suppress (alert action) | Silences an alert without resolving it; intended for planned maintenance windows only — suppressed alerts mask real future problems if left in place |
| Alert threshold | The numeric limit in a symptom definition at which a metric is considered anomalous; tuned post-incident to reduce noise without masking real problems |

---

## Related Scenarios

- [vSAN Disk or Component Failure](vsan-disk-component-failure.md) — vSAN degradation is one of the most common single events that triggers a cluster-wide alert storm.
- [NSX Edge Failure / BGP Down](nsx-edge-failure-bgp-down.md) — A BGP session drop on a T0 gateway produces a cascade of east-west latency and connectivity alerts.
- [NTP Drift / SSO Certificate Issues](ntp-drift-sso-certificate.md) — NTP drift generates cross-product auth and certificate alerts that appear as a storm with no obvious hardware cause.
