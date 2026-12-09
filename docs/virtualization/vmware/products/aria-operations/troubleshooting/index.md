---
description: "Aria Operations troubleshooting: cluster status, cloud proxy checks, Troubleshooting Workbench and support bundles, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations — Troubleshooting

<div class="kb-summary">
Troubleshooting VMware Aria Operations 8.18: administrative alerts and cluster status, cloud proxy problems with Broadcom's documented checks, the Troubleshooting Workbench for monitored objects, and support bundles for escalation.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Decide first whether the problem is Aria Operations itself (cluster, proxies) or an object it monitors.

```mermaid
flowchart LR
    S["Symptom"] --> P{"Product or<br/>monitored object?"}
    P -->|"product"| A["Admin UI, admin<br/>alerts, cprc-cli"]
    P -->|"object"| W["Troubleshooting<br/>Workbench"]
    A --> E["Support bundle,<br/>Broadcom case"]
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- The cluster and proxies are online and the alert has cleared
