---
description: "Aria Operations escalation: support bundles, cloud proxy bundles, details to collect and opening a Broadcom case."
tags:
  - aria-operations
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Operations — Escalation

<div class="kb-summary">
Escalating VMware Aria Operations problems to Broadcom Support: support bundles from the cluster and cloud proxies, the details to collect, and opening the case.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page gave support tiers and commands we couldn't check; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Cluster support\nbundle"
n_b: "Proxy bundle\n(cprc-cli -sb)"
n_c: "Open case at\nsupport.broadcom.com"
n_a -> n_b
n_b -> n_c
```

## Collect

- The version (for example 8.18.8) and cluster layout
- A support bundle from the admin interface (**Support > Support Bundles**)
- For proxy problems, `cprc-cli -sb true` (saved under `/storage/core/vmware-vrops-cprc/support`) and
  `/var/log/support/cprc.analysis.log`
- When the problem started and what changed

## Open the Case

Open it at [Broadcom Support](https://support.broadcom.com/) with the details above and the business impact.

## Verify resolution

- Broadcom confirms the fix, and the cluster and proxies are healthy

---

## See also

- [Aria Operations — Diagnostics](../diagnostics/)
- [Aria Operations — Common Issues](../common-issues/)
