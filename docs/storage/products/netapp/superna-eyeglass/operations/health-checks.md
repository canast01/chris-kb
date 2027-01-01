---
description: "Superna Eyeglass health checks: igls admin health, igls admin version, igls admin schedules, igls appliance report and DR readiness, from Superna's 2.15.1 documentation."
tags:
  - dell
  - operations

---
# Superna Eyeglass — Health Checks

<div class="kb-summary">
Health checks for Superna Eyeglass Disaster Recovery Edition: appliance health with igls admin health, versions, job schedules, the appliance report, and DR readiness on the DR Dashboard.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. These commands only read state. Run them over SSH on the appliance.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "igls admin health"
n_b: "igls admin version"
n_c: "igls admin schedules"
n_d: "DR Dashboard"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

```bash
igls admin health
```

```text title="Expected output (from Superna's docs)"
{"success": true}
```

Then:

```text
igls admin version
igls admin schedules
```

`igls admin version` shows the UI, REST and SCA versions; `igls admin schedules` lists the job schedules and whether
each is enabled.

## Appliance Report

`igls appliance report` parses the logs into a diagnostic report you can open at `https://<eyeglass-address>/report/`.

## DR Readiness

Open the **DR Dashboard**. Each policy, zone or pool shows OK, Warning or Error. Treat anything other than OK as
not ready, and fix it before a planned failover.

## Verify

- Health returns success, schedules are enabled and the DR Dashboard is all OK

---

## See also

- [Superna Eyeglass — Procedures](../procedures/)
- [Superna Eyeglass — CLI Reference](../cli-reference/)
- [Superna Eyeglass — Common Issues](../../troubleshooting/common-issues/)
