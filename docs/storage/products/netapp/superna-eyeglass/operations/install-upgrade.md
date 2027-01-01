---
description: "Superna Eyeglass install and upgrade: OVF deployment, offline .run upgrade, disk space and snapshot rules, and igls app pull-config, from Superna's 2.15.1 documentation."
tags:
  - dell
  - operations

---
# Superna Eyeglass — Install and Upgrade

<div class="kb-summary">
Installing and upgrading Superna Eyeglass Disaster Recovery Edition: the OVF or VHDX install, in-place upgrade with Superna's offline .run installer, and upgrading by moving to a new appliance with igls app pull-config.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Read the release notes for the target version, and Superna's
[upgrade guide](https://docs.superna.io/dellcyber/disasterrecovery/installation_guide/upgrade_guide/).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Read release notes"
n_b: "Snapshot the VM"
n_c: "In place or\nnew appliance?" {shape: diamond}
n_d: "Run .run installer"
n_e: "igls app pull-config"
n_a -> n_b
n_b -> n_c
n_c -> n_d: "In place"
n_c -> n_e: "New"
```

## Install

See [Deploy](../deploy/index.md).

## Upgrade in Place

1. Check the appliance disk is under 80% full, and take a VM snapshot.
2. Copy Superna's offline `.run` installer to the appliance and, as root:

```text
chmod 755 <filename>
./<filename>
```

## Upgrade to a New Appliance

Deploy the new appliance, then on it:

```text
igls app pull-config --ip=<old-appliance-ip> --user=<user>
```

## Verify

- `igls admin version` shows the new release, and the DR Dashboard is OK

---

## See also

- [Superna Eyeglass — Procedures](../procedures/)
- [Superna Eyeglass — Health Checks](../health-checks/)
- [Superna Eyeglass — Deploy](../../deploy/)
