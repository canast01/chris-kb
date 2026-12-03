---
tags:
  - dell
description: "Version history and release notes for Dell RecoverPoint."
---
# Dell RecoverPoint — Release Notes

*Applies to: Dell EMC Storage*

<div class="kb-summary">
Version history and release notes for Dell RecoverPoint.
</div>

![Release Notes](../../../../assets/recoverpoint-release-notes.svg)

## Version History

| Version | Source |
|---------|--------|
| RP4VMs 6.0.3 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 6.0.2.1 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 6.0.2 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 6.0.1.2 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 6.0.1.1 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 6.0.1 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 5.3.4.1 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |
| RP4VMs 5.3.4 | [Dell RP4VMs Info Hub (KB 000376653)](https://www.dell.com/support/kbdoc/en-us/000376653) |

These are the RecoverPoint for Virtual Machines releases on Dell's Info Hub, newest first. For RecoverPoint (classic),
the newest Dell guide used here is the 5.1.4.5 Administrator's Guide: check Dell's support site for current classic
releases. Read each release's notes for its changes.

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
