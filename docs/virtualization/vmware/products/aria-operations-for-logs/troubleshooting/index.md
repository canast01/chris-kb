---
description: "Aria Operations for Logs troubleshooting: disk space, AD sign-in, password resets, alert delivery, upgrades and support bundles, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Logs — Troubleshooting

<div class="kb-summary">
Troubleshooting VMware Aria Operations for Logs 8.18 with Broadcom's guidance: disk space, sign-in, alerts to Aria Operations, upgrades and support bundles.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Check **Management > Cluster** and **Management > System Monitor** first.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_h: "Cluster and\nSystem Monitor"
n_c: "Common Issues"
n_b: "Support bundle"
n_e: "Broadcom Support"
n_s -> n_h
n_h -> n_c
n_c -> n_b
n_b -> n_e
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- The symptom has gone, every node is connected and events arrive
