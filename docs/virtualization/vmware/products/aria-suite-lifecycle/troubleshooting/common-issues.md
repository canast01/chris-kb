---
description: "Aria Suite Lifecycle common issues from Broadcom's 8.18 troubleshooting chapter: DNS, IP details, binaries, content, imports, Workspace ONE Access and upgrades."
tags:
  - aria-lcm
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Aria Suite Lifecycle — Common Issues

<div class="kb-summary">
Problems VMware Aria Suite Lifecycle 8.18's troubleshooting chapter documents, with where to look for the fix: power-on failures, DNS and IP changes, binary mappings, content capture, imports, VMware Identity Manager and upgrades.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Each row names the section of Broadcom's troubleshooting chapter that has the fix.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_t: "Table below"
n_g: "Guide section"
n_s -> n_t
n_t -> n_g
```

| Symptom | Guide section |
|---|---|
| A large Aria Operations VM won't power on | Large VMware Aria Operations machine fails to power on |
| DNS server changed | Change in DNS server |
| Wrong IP given when deploying Lifecycle | Wrong IP details specified during deployment |
| Binary mappings are empty | Binary mappings are not populated |
| Content capture fails (secure fields, templates, Orchestrator) | Content capture fails with secure field; Cloud template capture fails; Capture, test, or release fails |
| Import or inventory sync fails | Import or inventory sync of VMware Aria Suite fails |
| Workspace ONE Access day-2 actions fail | Workspace ONE Access Day 2 operations fail when the root password expires |
| Workspace ONE Access cluster outage | Postgres cluster outage due to loss of delegate IP |
| Old version shown after an upgrade | VMware Aria Suite Lifecycle displays older version after upgrade |
| Lifecycle host name must change | Update VMware Aria Suite Lifecycle host name |

## Verify resolution

- The failed request succeeds when retried

---

## See also

- [Aria Suite Lifecycle — Diagnostics](../diagnostics/)
- [Aria Suite Lifecycle — Escalation](../escalation/)
- [Aria Suite Lifecycle — Health Checks](../../operations/health-checks/)
