---
tags:
  - srm
  - vmware
description: "Live Site Recovery (formerly SRM) 9.0 release dates and builds, from the Broadcom guide."
---
# VMware SRM — Release Notes

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*

<div class="kb-summary">
Live Site Recovery (formerly SRM) 9.0 release dates and builds, from the Broadcom guide.
</div>

![Release Notes](../../../../assets/srm-release-notes.svg)

## Version History

These dates and builds are from Broadcom's 9.0 guide. **Newer releases may be out**, and 9.1 is in
the [Protection and Recovery guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1.html).
This list doesn't tell you which version to use.

| Version | Released | Build | Summary |
|---|---|---|---|
| [9.0.2.4](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 20 April 2026 | 25343257 | Updated digital license file. See KB 437266 |
| [9.0.2.3](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 28 November 2025 | 25068549 | Security and bug fixes, plus Photon OS updates |
| [9.0.2.2](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 19 March 2025 | 24639343 | Security and bug fixes, plus Photon OS updates |
| [9.0.2.1](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 4 December 2024 | 24401766 | See the guide |
| [9.0.2](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 8 August 2024 | 24170540 | See the guide |
| [9.0.1](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 25 June 2024 | 24035875 | See the guide |
| [9.0](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf) | 19 March 2024 | 23464738 | See the guide |

If your vCenters use Enhanced Linked Mode, the vCenters at the two sites must be **direct
replication partners**, or the upgrade might fail. Follow the [upgrade steps](operations/install-upgrade.md).

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
