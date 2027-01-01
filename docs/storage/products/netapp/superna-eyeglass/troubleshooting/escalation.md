---
description: "Superna Eyeglass escalation: logs and details to collect, Support Backup, phone-home log upload and planned-failover cases, from Superna's 2.15.1 documentation."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# Superna Eyeglass — Escalation

<div class="kb-summary">
Escalating Superna Eyeglass problems to Superna Support: what to collect, sending logs with Support Backup or phone-home, and opening a planned-failover case in advance.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Earlier versions of this page gave version numbers, commands and support tiers we couldn't check; they've
been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Collect details"
n_b: "Support Backup\nor phone-home upload"
n_c: "Open case at\nsupport.superna.net"
n_a -> n_b
n_b -> n_c
```

## Collect

- `igls admin version` output
- The OneFS versions of the clusters
- A **Support Backup** archive, or upload logs through phone-home
- The DR Dashboard item and the time the problem started

## Open the Case

Open it at [Superna Support](https://support.superna.net). For a **planned failover**, Superna asks for support logs 7
days ahead, opened as a planned failover case.

## PowerScale Problems

If the problem is in SyncIQ or OneFS itself, open a case with Dell as well.

## Verify resolution

- Superna confirms the fix, and the DR Dashboard is OK

---

## See also

- [Superna Eyeglass — Diagnostics](../diagnostics/)
- [Superna Eyeglass — Common Issues](../common-issues/)
