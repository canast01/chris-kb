---
description: "Horizon 8 FAQ: Omnissa, limits, backups, restores, upgrades and load balancer health checks, from Omnissa's documentation."
tags:
  - horizon
  - faq
  - operations

---
# Horizon — FAQ

<div class="kb-summary">
Answers to common Omnissa Horizon 8 questions from Omnissa's documentation: who makes Horizon now, limits, backups, restores, upgrades and health checks.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## General

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_g: "Omnissa documentation"
n_q -> n_f
n_f -> n_g
```

### Who makes Horizon now?

Omnissa. Documentation is at docs.omnissa.com and paths use `Omnissa` (for example `C:\Program Files\Omnissa\Horizon`).

### How many sessions can a pod handle?

Up to 20,000, with up to seven Connection Servers of 4,000 sessions each (2,000 when tunnelling).

## Operations

### Do replicas count as a backup?

No. Schedule configuration backups in Horizon Console.

### Can I import a scheduled backup directly?

No. Backups are encrypted; decrypt with `vdmimport -d` and the data recovery password, then import with `vdmimport -f`.

### What should a load balancer check?

`HEAD /favicon.ico` every 30 seconds; 200 is healthy, 503 is administratively disabled.

### Can I downgrade after an upgrade?

No. Snapshot and export the configuration first.
