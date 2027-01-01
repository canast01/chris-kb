---
description: "Horizon 8 health checks: Monitor > Infrastructure, gateway services, backups, vdmadmin -H health monitors and load balancer favicon check, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — Health Checks

<div class="kb-summary">
Health checks for Omnissa Horizon 8 from Omnissa's guides: Connection Server status in Monitor > Infrastructure, gateway services in the dashboard, recent backups, vdmadmin health monitors, and the favicon.ico check load balancers use.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. `vdmadmin` runs on a Connection Server as a user with the Administrators role on the root access group.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Monitor >\nInfrastructure"
n_b: "Dashboard: gateway\nservices"
n_c: "Last backup"
n_d: "vdmadmin -H"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. **Monitor > Infrastructure > Connection Server** (2503 and later): every server's status, replication, certificate
   and connected services (vCenter, ESXi, datastores, domains, event database) are healthy.
2. **Monitor > Dashboard > System Health > View**, then **View Services Status** for each server's gateway services.
3. **Settings > Servers > Backup**: the latest automatic backup is recent.
4. On a Connection Server, list the health monitors (in `C:\Program Files\Omnissa\Horizon\Server\tools\bin`):

```bash
vdmadmin -H -list -xml
```

```text title="What to look for"
Monitors CBMonitor (Connection Servers), DBMonitor (event database), DomainMonitor (domains), SGMonitor (gateways)
and VCMonitor (vCenter). Check each monitor's instances for problems.
```

5. Load balancers should see HTTP 200 from `HEAD /favicon.ico` on each Connection Server; 503 means administratively
   disabled.

## Verify

- All servers healthy, gateway services available, and a backup from the expected schedule

---

## See also

- [VMware Horizon — Common Issues](../../troubleshooting/common-issues/)
- [Horizon — Procedures](../procedures/)
- [Horizon — CLI Reference](../cli-reference/)
