---
description: "Horizon 8 common issues: unhealthy Connection Server, gateway services, load balancer health, schema master errors and memory warnings, from Omnissa's documentation."
tags:
  - horizon
  - troubleshooting
  - vmware
search:
  boost: 1.5
---
# Horizon — Common Issues

<div class="kb-summary">
Common Omnissa Horizon 8 problems and first checks from Omnissa's guides: a Connection Server marked unhealthy, gateway services unavailable, a load balancer sending users to a disabled server, an install or upgrade blocked by the LDAP schema master, and memory warnings.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Earlier versions of this page used PowerShell cmdlets that aren't in Omnissa's documents; they've been
removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_h: "Monitor >\nInfrastructure"
n_f: "Fix in the table"
n_s -> n_h
n_h -> n_f
```

| Symptom | First check |
|---|---|
| A Connection Server shows a problem | Monitor > Infrastructure > Connection Server > View: the summary lists issues, replication status, certificate and connected services |
| Users can't connect through a gateway | Monitor > Dashboard > System Health > View Services Status; check the Blast or PCoIP Secure Gateway is available |
| Load balancer sends users to a server under maintenance | A disabled server returns 503 on `/favicon.ico`; the load balancer must treat that as down |
| Installer or upgrade stops with an LDAP schema master error | Bring up every node in the LDAP cluster; if the schema master was removed, follow the schema master steps in [Known Issues](known-issues.md) |
| Event every 12 hours about memory | The server has less than 10 GB; add memory and restart the Connection Server service. Don't change the JVM heap size |
| Console unreachable on the server itself | Use `https://127.0.0.1/admin`, not `localhost` |

## Verify

- The server and its services show healthy again in Horizon Console

---

## See also

- [Horizon — Diagnostics](../diagnostics/)
- [Horizon — Escalation](../escalation/)
- [VMware Horizon — Health Checks](../../operations/health-checks/)
