---
tags:
  - operations
  - security
description: "Put events from many systems on one timeline: which system depends on which, and where each one keeps its logs."
---
# Event Correlation

<div class="kb-summary">
Put events from many systems on one timeline: which system depends on which, and where each one keeps its logs.
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Collect the logs\nof all systems"
b: "Bring them to\none time zone"
c: "Sort by time"
d: "Find the first\nunusual event"
e: "Does it explain\nthe later ones?"
f: "Likely cause:\nprove it"
a -> b -> c -> d -> e
e -> f: "yes"
e -> d: "no"
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Timing:** some steps can interrupt service or change data. Read each one to the end, check what it affects, and use an approved window for changes
- **Not at the same time:** no upgrade or data move is running on the same systems
- **Notes:** save what you see before and after

---

## Dependency Map (template)

Document for each critical service:

```text
Service: ERP Application
  → App server: app01, app02
      → Database: db01 (Oracle)
          → Storage: ONTAP SVM prod-svm, volume erp-data
              → SAN fabric: MDS-A, MDS-B, Zone: erp_zone
      → Load balancer: F5-prod VIP 10.10.10.100
  → Auth: AD domain controllers dc01, dc02
  → DNS: 10.10.10.53
```

## Cross-Platform Log Locations

| System | Log location |
|---|---|
| Linux OS | `/var/log/messages`, `/var/log/syslog`, `journalctl` |
| Windows | Event Viewer: System, Application, Security |
| ONTAP | EMS: `event log show -severity error` |
| VMware | `/var/log/vmkernel.log`, vCenter Events |
| Cisco NX-OS | `show logging last 100` |
| Brocade FOS | `errShow` |

---

## Verify

- All events are on **one** timeline, in the same time zone
- The cause you found explains **all** of them, and it came first

## See also

- [Security Operations — Log Retention](../log-retention/)
- [Security Operations — Runbooks](../runbooks/)
- [Security — Authentication Failures](../../troubleshooting/authentication-failures/)
