---
tags:
  - dell
  - operations
description: "Dell VPLEX install and upgrade: GeoSynchrony support status from the 6.2 SP2 P1 release notes, NDU with ndu pre-check and ndu start, and the VPLEX Witness change for 6.2.2 P1."
---
# Dell VPLEX — Install & Upgrade

<div class="kb-summary">
Installing and upgrading Dell VPLEX GeoSynchrony: which versions are still supported according to Dell's 6.2 SP2 Patch 1 release notes (6.2.2.1.0.40, July 2026), and how non-disruptive upgrades (NDU) work with ndu pre-check and ndu start, following Dell's SolVe procedures.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Install & Upgrade](../../../../../assets/storage-dell-vplex-operations-install-upgrade.svg)

## Before you begin

Facts come from Dell's **VPLEX GeoSynchrony 6.2 SP2 Patch 1 Release Notes** (Rev. A00, July 2026) and the
**VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). Installation and upgrades follow
the procedures Dell generates in **SolVe Desktop / SolVe Online**; this page doesn't replace them.

## GeoSynchrony Support Status

From the 6.2 SP2 P1 release notes ([Dell Support](https://www.dell.com/support)):

| Version | Status in the release notes |
|---|---|
| 6.2 SP2 Patch 1 (6.2.2.1.0.40) | Current release (July 2026) |
| 6.2 SP1 | End of service support (EOSS) on July 31, 2029 |
| 6.2 Patch 7 | EOSS on July 31, 2025 |
| 6.2 P0 to P7 | End of service life (EOSL) |
| 5.5.x, 6.0.x, 6.1.x | EOSL |

Dell recommends upgrading to the latest target code or the latest supported version. Check the current target code on
Dell's support site before you plan.

## New Installations

The release notes list the documents to use, in order: the GeoSynchrony 6.2.2.1 release notes, the CLI guide, and the
product guide, together with the **Installing a VPLEX in a Customer Rack** and configuration procedures in SolVe
Online. Initial setup uses the EZ-Setup wizard; see [Deploy](../deploy/index.md).

## Non-Disruptive Upgrade (NDU)

From the CLI guide:

```text
VPlexcli:/> health-check
VPlexcli:/> ndu pre-check
VPlexcli:/> ndu status
```

- `ndu pre-check` checks that the upgrade path is supported, the configuration supports NDU, and clusters and volumes
  are healthy. **It must run within 24 hours before the NDU starts.**
- Fix **every** issue the pre-check reports before `ndu start`. `ndu start` has options to skip pre-checks; use them
  only when you fully understand the problem, because skipping checks risks data unavailability.
- Dell recommends upgrading with the procedure from SolVe Desktop, which gives the exact `ndu start` command for your
  system.
- `ndu status` shows progress.

## Upgrading to 6.2.2 P1

The release notes say:

- After the NDU to 6.2.2 P1, follow **KBA 000225190**: it runs a script that fixes Cluster Witness configuration
  issues, updates the platform health check, and installs support tools.
- **VPLEX Witness** can't be upgraded from SLES 11 to SLES 15. Unconfigure it before the upgrade, then reconfigure it
  with the SLES 15 based OVA (`cws-server-6.2.2.1.0.40.ova`, or the VHD). Configuring Witness needs help from Dell
  support.
- Cluster Witness must be in a third failure domain, with power and network separate from both clusters.

## Verify

- `version -a` shows the new version on every component
- `health-check` shows no errors and `cluster status` shows **ok** at every cluster
- For a Metro, `ll /cluster-witness` shows Witness working again
- Hosts have all their paths

---

## See also

- [Vplex — Procedures](../procedures/)
- [Vplex — Health Checks](../health-checks/)
- [Vplex — Deploy](../../deploy/)
