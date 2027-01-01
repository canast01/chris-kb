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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_p: "Product or\nmonitored object?" {shape: diamond}
n_a: "Admin UI, admin\nalerts, cprc-cli"
n_w: "Troubleshooting\nWorkbench"
n_e: "Support bundle,\nBroadcom case"
n_s -> n_p
n_p -> n_a: "product"
n_p -> n_w: "object"
n_a -> n_e
```

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Known Issues](known-issues.md)
- [Escalation](escalation.md)

## Verify resolution

- The cluster and proxies are online and the alert has cleared
