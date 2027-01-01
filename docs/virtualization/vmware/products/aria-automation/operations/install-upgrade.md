---
description: "Aria Automation install and upgrade: Aria Suite Lifecycle, order of upgrades, snapshots and checks, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - vmware

---
# Aria Automation — Install and Upgrade

<div class="kb-summary">
Installing and upgrading VMware Aria Automation 8.18: both are done through Aria Suite Lifecycle. Upgrade Lifecycle and Workspace ONE Access first as needed, check the interoperability matrix, snapshot, then upgrade from the environment.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. The Aria Automation guide refers upgrades to "Upgrading Aria Suite Lifecycle and Aria Suite Products".

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check interop\nmatrix"
n_b: "Upgrade Lifecycle\nif needed"
n_c: "Snapshot"
n_d: "Upgrade from\nLifecycle environment"
n_e: "Check pods"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Install

See [Deploy](../deploy/index.md).

## Upgrade

1. Check the VMware Product Interoperability Matrix for Lifecycle, Workspace ONE Access and Aria Automation versions.
2. Upgrade Aria Suite Lifecycle first if the new version needs it.
3. Take snapshots as Lifecycle's upgrade wizard offers.
4. In Lifecycle, map the upgrade binary and start the Aria Automation upgrade from its environment.
5. Follow the request in Lifecycle until it finishes.

## Verify

- `kubectl get pods --all-namespaces` shows every service Running or Completed, and the version is correct

---

## See also

- [Aria Automation — Health Checks](../health-checks/)
- [Aria Automation — Common Issues](../../troubleshooting/common-issues/)
- [Aria Automation — Operational Procedures](../procedures/)
