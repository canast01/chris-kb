---
description: "Aria Operations install and upgrade: PAK files, snapshots of every node, preserving content, pre-update checks and Software Update, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware
---
# Aria Operations — Install and Upgrade

<div class="kb-summary">
Upgrading VMware Aria Operations 8.18 following Broadcom's steps: download the right PAK file, take the cluster offline and snapshot every node, preserve customized content, then install the PAK from Software Update in the admin interface.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

- Download the correct PAK file. With cloud proxies, use the upgrade PAK that includes the cloud proxy.
- Replace remote collectors with cloud proxies before upgrading to 8.16 or later (KB 83059).
- Clone or export customized content: the upgrade overwrites changes to out-of-the-box alerts, symptoms,
  recommendations, policies, views, dashboards, widgets and reports.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Take cluster\noffline"
n_b: "Snapshot each node\n(no memory, no quiesce)"
n_c: "Admin UI: Software\nUpdate, install PAK"
n_d: "Verify, then\ndelete snapshots"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Install

See [Deploy](../deploy/index.md).

## Upgrade

1. In `https://<primary-node>/admin`, click **Take Offline**.
2. In the vSphere Client, snapshot every node without memory and without quiescing.
3. In the admin interface, **Software Update > Install a Software Update**, and follow the wizard to upload and install
   the PAK.
4. Read the licence agreement and update information, and continue. The OS is updated and each VM restarts; this can
   take hours on large clusters.

The update runs pre-checks first. Broadcom describes how to skip them, but warns this can cause blocking failures.

## Verify

- The cluster is online at the new version; then delete the snapshots, as they slow the nodes down

---

## See also

- [Aria Operations Health Checks](../health-checks/)
- [Aria Operations Common Issues](../../troubleshooting/common-issues/)
- [Aria Operations Procedures](../procedures/)
