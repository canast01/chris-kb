---
description: "Horizon 8 upgrades: order of components, Connection Server preparation, in-place upgrades in a replicated group, no downgrade, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — Install and Upgrade

<div class="kb-summary">
Upgrading Omnissa Horizon 8 in Omnissa's order: clients, then prepare and upgrade Connection Servers one at a time (snapshot, vdmexport, disable in the load balancer), then Edge appliances, group policies, vSphere and finally Horizon Agents.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Check upgrade paths in the Product Interoperability Matrix. After upgrading a Connection Server you can't
downgrade it.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Clients"
n_b: "Connection Servers\n(one at a time)"
n_c: "Edge appliances"
n_d: "GPO templates"
n_e: "vCenter, ESXi"
n_f: "Horizon Agents"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```

## Install

See [Deploy](../deploy/index.md).

## Prepare (once per replicated group)

- Snapshot the Connection Server VM and back up the Horizon LDAP with `vdmexport`.
- Record each server's IP address, name and settings in Horizon Console.
- Check the vCenter certificate is CA-signed and the licence covers the new version.

## Upgrade Each Connection Server

1. Disable it in Horizon Console (**Settings > Servers > Connection Servers > Disable**), which takes it out of the load
   balancer.
2. Run the new installer (`Omnissa-Horizon-Connection-Server-x86_64-<version>-<build>.exe`); it detects the old version
   and upgrades in place, including the Horizon LDAP. No reboot is needed.
3. Enable it again and move to the next. Budget 15 to 30 minutes per server.

## Verify

- All Connection Servers show the new version and healthy status, then upgrade the remaining components in order

---

## See also

- [VMware Horizon — Health Checks](../health-checks/)
- [VMware Horizon — Common Issues](../../troubleshooting/common-issues/)
- [Horizon — Procedures](../procedures/)
