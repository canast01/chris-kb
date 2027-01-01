---
description: "Horizon 8 procedures: disable and enable Connection Servers, restart services, event logging to syslog or file and log collection, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — Procedures

<div class="kb-summary">
Procedures for Omnissa Horizon 8 from Omnissa's guides: disabling a Connection Server for maintenance, stopping and starting the Connection Server service, sending events to syslog, and collecting logs from the console.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Stopping services disconnects users from new sessions; use a maintenance window.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Disable server\nin Console"
n_b: "Remove from\nload balancer"
n_c: "Work on server"
n_d: "Enable again"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

**Disable a Connection Server for maintenance**

In Horizon Console, **Settings > Servers > Connection Servers**, select the server and **Disable**. Load balancers then
get HTTP 503 from its `/favicon.ico` health check.

**Stop or start services**

Open `services.msc` and stop, start or restart only the **Omnissa Horizon Connection Server** service; it controls the
Framework, Message Bus, Security Gateway and other dependent services. Don't stop the other component services yourself.

**Send events to syslog or files**

**Settings > Event Configuration**: add syslog servers (default UDP 514) and choose whether to write events to files
(local folder up to 300 MB, or a UNC share). Syslog traffic isn't encrypted, so Omnissa recommends network-level
protection such as IPsec.

**Collect logs**

**Troubleshooting > Log Collection** in Horizon Console creates log bundles for Connection Servers, pools and farms.

## Verify

- The server is enabled again and shows healthy under Monitor > Infrastructure

---

## See also

- [VMware Horizon — Health Checks](../health-checks/)
- [VMware Horizon — Common Issues](../../troubleshooting/common-issues/)
- [Horizon — CLI Reference](../cli-reference/)
