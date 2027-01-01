---
description: "Aria Suite Lifecycle install, upgrade and patching: System Upgrade (online, URL or CD-ROM), updaterepo ISO, patch mapping and System Patches, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — Install and Upgrade

<div class="kb-summary">
Upgrading and patching VMware Aria Suite Lifecycle 8.18 itself, following Broadcom's steps: snapshot, System Upgrade from online, a repository URL or CD-ROM, and patches mapped and installed from Settings > System Patches.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

- Take a snapshot of the appliance.
- Make sure no important requests are running: the upgrade restarts services and reboots the appliance.
- For URL or CD-ROM upgrades, download the `...-updaterepo.iso` from the Broadcom Support Portal. The Aria Automation
  Easy Installer ISO can't be used to upgrade Lifecycle.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Snapshot"
n_b: "Settings >\nSystem Upgrade"
n_c: "Check Online,\nURL or CD-ROM"
n_d: "Upgrade"
n_e: "Verify version"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Install

See [Deploy](../deploy/index.md).

## Upgrade Lifecycle

1. **My Services > Lifecycle Operations > Settings > System Upgrade**.
2. Choose **Check Online** (needs access to `vapp-updates.vmware.com`), **URL** (an unauthenticated repository holding
   the extracted ISO) or **CD-ROM** (the ISO in the appliance's virtual CD-ROM drive).
3. **Check for Upgrade**, then run it.

## Patch Lifecycle

1. Snapshot the appliance. Copy the `vrslcm-8.##.0-PatchX.patch` file to `/data` on the appliance.
2. **Settings > Binary Mapping > Patch Binaries**: enter the path, **Discover**, select the patch and **Add**.
3. **Settings > System Patches > New Patch**, select it, **Install**. Services restart and you're returned to the login
   page.

For Patch 10, install the VMware Identity Manager 3.3.7 security patch first if Lifecycle manages it (KB 456519), and
coming from Patch 3, delete `/data/tmp_patch_storage` first.

## Verify

- **Settings > System Patches > Patch Details** shows the new patch, and requests run normally

---

## See also

- [Aria Suite Lifecycle — Health Checks](../health-checks/)
- [Aria Suite Lifecycle — Common Issues](../../troubleshooting/common-issues/)
- [Aria Suite Lifecycle — Procedures](../procedures/)
