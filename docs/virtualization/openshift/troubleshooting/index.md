---
tags:
  - troubleshooting
search:
  boost: 1.5
description: "How to find the cause of OpenShift problems, collect data and contact Red Hat Support."
---
# OpenShift — Troubleshooting

<div class="kb-summary">
How to find the cause of OpenShift problems, collect data and contact Red Hat Support.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

check_events_and_logs: "Check events and logs" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
collect_data: "Collect data" {shape: rectangle}
contact_red_hat_if_needed: "Contact Red Hat if needed" {shape: rectangle}

check_events_and_logs -> find_the_cause
find_the_cause -> collect_data
collect_data -> contact_red_hat_if_needed
```

## Sub-Page Index

| Symptom | Go To |
|---|---|
| CrashLoopBackOff, ImagePullBackOff, Pending, OOMKilled, node NotReady, operator Degraded | [Common Issues](common-issues/) |
| Collecting must-gather, etcd checks, packet captures and node logs | [Diagnostics](diagnostics/) |
| Opening a Red Hat Support case, SOS reports and what not to send | [Escalation](escalation/) |

<div class="kb-grid">
  <a class="kb-card" href="common-issues/">
    <span class="kb-card-title">Common Issues</span>
    <span class="kb-card-desc">CrashLoopBackOff, ImagePullBackOff, node NotReady, pending pods, OOMKilled, etcd latency, DNS failures</span>
  </a>
  <a class="kb-card" href="diagnostics/">
    <span class="kb-card-title">Diagnostics</span>
    <span class="kb-card-desc">must-gather, oc adm inspect, metrics, logs, packet captures and etcd checks</span>
  </a>
  <a class="kb-card" href="escalation/">
    <span class="kb-card-title">Escalation</span>
    <span class="kb-card-desc">Red Hat Support cases, SOS reports and what not to send</span>
  </a>
</div>
