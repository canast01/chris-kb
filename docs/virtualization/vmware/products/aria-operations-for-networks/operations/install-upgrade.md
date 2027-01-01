---
description: "Aria Operations for Networks 6.14 upgrades: prerequisites, disk space, offline and online upgrade, from Broadcom's documentation."
tags:
  - aria-networks
  - operations
  - vmware
---
# Aria Operations for Networks — Install and Upgrade

<div class="kb-summary">
Upgrading Aria Operations for Networks 6.14 following Broadcom's guide: back up, snapshot, check free space (/tmp 1 GB, /home 5 GB, /var 40 GB on the platform), raise the UI session timeout, then upload the bundle for a single-click offline upgrade, or use online upgrade.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

- Back up the deployment and snapshot every VM. All nodes must be online.
- A new licence key is needed only for a major version upgrade (Broadcom Support portal, My Entitlements).
- Free space on platform and collectors: `/tmp` 1 GB, `/home` 5 GB; on the platform also `/var` 40 GB and `/` 8 GB
  (Platform1 only).
- Raise **Settings > System Configuration > User Session Timeout** to at least two hours.
- Note counts to compare afterwards (VMs, firewall rules, security groups).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Back up,\nsnapshot"
n_b: "Check space"
n_c: "Upload bundle,\ncheck MD5"
n_d: "Upgrade"
n_e: "Compare counts"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Install

See [Deploy](../deploy/index.md).

## Offline Upgrade

Single-click offline upgrade is supported from 3.7 and later. Download the bundle, check its MD5 sum, upload it in
the UI and start the upgrade. Follow the interoperability matrix upgrade path.

## Online Upgrade

`online-upgrade show`, `online-upgrade enable` and `online-upgrade disable` in the CLI control it. Keep latency to
the upgrade server under 500 ms.

## Verify

- `show-version` shows the new version; `show-version history` lists upgrades and patches

---

## See also

- [vRNI Health Checks](../health-checks/)
- [vRNI Common Issues](../../troubleshooting/common-issues/)
- [AON Operational Procedures](../procedures/)
