---
description: "Aria Automation escalation: vracli log-bundle, deployment and request details, versions and opening a Broadcom case."
tags:
  - aria-automation
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Automation — Escalation

<div class="kb-summary">
Escalating VMware Aria Automation problems to Broadcom Support: the log bundle, deployment details and versions to collect, and opening the case.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page gave support tiers and commands we couldn't check; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "vracli log-bundle"
n_b: "Deployment and\nrequest details"
n_c: "Open case at\nsupport.broadcom.com"
n_a -> n_b
n_b -> n_c
```

## Collect

- Aria Automation, Lifecycle and Workspace ONE Access versions
- A log bundle from `vracli log-bundle` (run on one node)
- The failed deployment's name, request ID and error from Assembler
- Output of `kubectl get pods --all-namespaces` if the platform is unhealthy

## Open the Case

Open it at [Broadcom Support](https://support.broadcom.com/) with the details above and the business impact.

## Verify resolution

- Broadcom confirms the fix and requests succeed

---

## See also

- [Aria Automation — Diagnostics](../diagnostics/)
- [Aria Automation — Common Issues](../common-issues/)
