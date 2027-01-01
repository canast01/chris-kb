---
description: "Horizon 8 diagnostics: console log collection, support tool log levels and bundles, agent log paths and vdmadmin -H, from Omnissa's documentation."
tags:
  - horizon
  - troubleshooting
  - vmware
search:
  boost: 1.5

---
# Horizon — Diagnostics

<div class="kb-summary">
Collecting diagnostics for Omnissa Horizon 8: Log Collection in Horizon Console, the Connection Server support tool (log levels 0 to 3 and a vdm-sdct bundle on the desktop), Horizon Agent log locations and the vdmadmin health monitors.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Sign in to a Connection Server as a user in the Administrators role. Console log collection needs the
Collection Operation Logs privilege.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Raise log level"
n_b: "Reproduce"
n_c: "Generate bundle\n(vdm-sdct)"
n_d: "Reset level"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Horizon Console

**Troubleshooting > Log Collection**: choose the feature and level, then download bundles for Connection Servers,
desktop pools and farms.

## Support Tool on a Connection Server

1. Start menu, **Horizon > Set View Connection Server Log Levels**, and enter a level:

| Level | Meaning |
|---|---|
| 0 | Reset to the default |
| 1 | Normal |
| 2 | Debug (default) |
| 3 | Full |

2. Reproduce the problem.
3. Start menu, **Horizon > Generate View Connection Server Log Bundle**. Files go to a `vdm-sdct` folder on the
   desktop.

## Agent Logs

Horizon Agent logs are in `<drive>:\ProgramData\Omnissa\Horizon\logs`; installer logs are in the installing user's
`AppData\Local\Temp`. Group Policy can change the location.

## Health Monitors

`vdmadmin -H -list -xml` lists the monitors (CBMonitor, DBMonitor, DomainMonitor, SGMonitor, VCMonitor) and their
instances.

---

## See also

- [Horizon — Common Issues](../common-issues/)
- [Horizon — Escalation](../escalation/)
