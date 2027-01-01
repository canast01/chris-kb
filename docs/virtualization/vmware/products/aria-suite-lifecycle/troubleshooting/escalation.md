---
description: "Aria Suite Lifecycle escalation: request details, logs and version to collect, and opening a Broadcom case."
tags:
  - aria-lcm
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Suite Lifecycle — Escalation

<div class="kb-summary">
Escalating VMware Aria Suite Lifecycle problems to Broadcom Support: what to collect from requests and logs, and opening the case.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page gave support tiers and commands we couldn't check; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Collect details"
n_b: "Logs"
n_c: "Open case at\nsupport.broadcom.com"
n_a -> n_b
n_b -> n_c
```

## Collect

- The Lifecycle version and patch level (**Settings > System Patches**)
- The failed request's ID, step and message
- `/var/log/vrlcm/vrlcm-server.log` and `vrlcm-xserver.log` from the time of the failure
- Product logs, if a product step failed

## Open the Case

Open it at [Broadcom Support](https://support.broadcom.com/) with the details above and the business impact.

## Verify resolution

- Broadcom confirms the fix and the request succeeds

---

## See also

- [Aria Suite Lifecycle — Diagnostics](../diagnostics/)
- [Aria Suite Lifecycle — Common Issues](../common-issues/)
