---
description: "Superna Eyeglass common issues: web access, AD sign-in over SMB, cluster API access, DNS delegation and MTU, from Superna's 2.15.1 documentation."
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5

---
# Superna Eyeglass — Common Issues

<div class="kb-summary">
Common Superna Eyeglass problems and what Superna's documentation points to: web interface access, AD sign-in, cluster connection, readiness warnings and slow pages.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Run `igls admin health` first.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_t: "Table below"
n_r: "igls appliance report"
n_s -> n_t
n_t -> n_r
```

| Symptom | Check |
|---|---|
| Web interface won't load | Port 443 open from your network; use Chrome |
| Pages don't update live | Websocket ports 2011 and 2012 open |
| AD users can't sign in | The cluster's System zone has an AD provider; SMB 2 on 445 open to it; sign in as `user@domain` |
| A cluster won't connect | OneFS API port 8080 and SSH 22 open; the `eyeglass` account's privileges and password |
| Access zone readiness errors about DNS | Dual DNS delegation for SmartConnect names; UDP 53 to the GroupNet DNS servers |
| Odd timeouts or slow transfers | ICMP blocked can drop the MTU to 536 bytes |
| Time-related errors | VM time sync with the host is off, and NTP matches the clusters |

## Verify resolution

- The symptom has gone and the DR Dashboard is OK

---

## See also

- [Superna Eyeglass — Diagnostics](../diagnostics/)
- [Superna Eyeglass — Escalation](../escalation/)
- [Superna Eyeglass — Health Checks](../../operations/health-checks/)
