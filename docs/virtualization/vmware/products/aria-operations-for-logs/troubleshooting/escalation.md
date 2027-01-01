---
description: "Aria Operations for Logs escalation: details to collect, support bundles and opening a Broadcom case, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Logs — Escalation

<div class="kb-summary">
Escalating VMware Aria Operations for Logs problems to Broadcom Support: what to collect, making a support bundle, and opening the case.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page gave support tiers and commands we couldn't check; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Collect details"
n_b: "Support bundle"
n_c: "Open case at\nsupport.broadcom.com"
n_a -> n_b
n_b -> n_c
```

## Collect

- The exact version, from **Management > Cluster**
- Node count and sizes, and whether the integrated load balancer is used
- When the problem started and what changed
- A support bundle (see [Diagnostics](diagnostics.md)); Broadcom asks for a cluster-wide bundle only when needed

## Open the Case

Open it at [Broadcom Support](https://support.broadcom.com/) with the details above and the business impact.

## Verify resolution

- Broadcom confirms the fix and health checks pass

---

## See also

- [Aria Operations for Logs — Diagnostics](../diagnostics/)
- [Aria Operations for Logs — Common Issues](../common-issues/)
