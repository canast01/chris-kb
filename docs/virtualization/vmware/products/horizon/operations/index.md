---
description: "Horizon 8 operations: health, backups, events, upgrades and vdmadmin, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — Operations

<div class="kb-summary">
Running Omnissa Horizon 8 day to day: Connection Server health, scheduled configuration backups, event logging, upgrades in the right order and vdmadmin tasks.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Most tasks are in Horizon Console at `https://<connection-server>/admin`.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Monitor >\nInfrastructure"
n_b: "Backups\nscheduled"
n_c: "Events to DB\nor syslog"
n_d: "Upgrades in\norder"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
