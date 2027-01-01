---
description: "Aria Operations for Logs install and upgrade: incremental upgrade path, snapshot first, Upgrade from PAK on Management > Cluster, and maintenance-mode nodes, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - operations
  - vmware
---
# Aria Operations for Logs — Install and Upgrade

<div class="kb-summary">
Installing and upgrading VMware Aria Operations for Logs 8.18: the OVA install, the incremental upgrade path, and upgrading a cluster from the primary node with a .pak file.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

- Upgrades must be incremental: for example 8.10 → 8.12 → 8.14, never skipping a release. Check the path in Broadcom's
  "VMware Aria Operations for Logs Upgrade Path" table.
- Take a snapshot or backup of every node, and download the `.pak` file for the target release.
- Note any nodes in maintenance mode: the upgrade brings them all back online.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check path"
n_b: "Snapshot all nodes"
n_c: "Management > Cluster:\nUpgrade from PAK"
n_d: "Accept EULA"
n_e: "Workers upgrade\nautomatically"
n_f: "Verify"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```

## Install

See [Deploy](../deploy/index.md).

## Upgrade

1. Sign in to the primary node's web interface.
2. **Management > Cluster**, **Upgrade from PAK**, and upload the `.pak` file.
3. Accept the EULA, and choose whether to take part in CEIP.
4. After the primary node, the rest of the cluster upgrades automatically. An email to the admin confirms completion.
5. Put back into maintenance mode any nodes that were in it before.

## Verify

- All nodes show the new version and are connected
- If the upgrade fails with "Signature of the PAK file cannot be validated", see [Common Issues](../troubleshooting/common-issues.md)

---

## See also

- [Aria Operations for Logs — Health Checks](../health-checks/)
- [Aria Operations for Logs — Common Issues](../../troubleshooting/common-issues/)
- [Aria Ops for Logs — Procedures](../procedures/)
