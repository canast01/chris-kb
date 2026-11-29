---
tags:
  - san
description: "Version history and release notes for Brocade Fabric OS."
---
# Brocade Fabric OS — Release Notes

*Applies to: Brocade FOS 9.x*

<div class="kb-summary">
Version history and release notes for Brocade Fabric OS.
</div>

![Release Notes](../../../assets/fabric-os-release-notes.svg)

## Version History

Checked against Broadcom on 2026-11-29. Versions without a verified date were removed.

!!! danger "Check these before upgrading to 10.x"
    - **The upgrade is blocked if certain features are set up or in use.** They include RADIUS,
      TACACS+, Telnet, FTP, HTTP, SNMPv1 and TLS below 1.2. Set up and test another login
      method first. See the [Release notes](https://docs.broadcom.com/doc/FOS-1001-RN) for the full list.
    - **From 9.2.1x, it's disruptive** (`firmwaredownload -s`). Broadcom doesn't recommend
      that for production.
    - **You can't upgrade directly from 9.2.0x or 9.1.x.** From 9.2.0x, go to 9.2.2x, then
      10.0.0. From 9.1.x, go to 9.2.0x first, and install the TruFOS certificate before 9.2.x.
    - **On Gen 8, you can't downgrade** from 10.0.1 to 10.0.0.
    - **Gen 7 in Access Gateway mode:** read the QoS zone and SDDQ notes first.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 10.0.1 | 2026-06-25 | Supports all Gen 7 and Gen 8 hardware. Nondisruptive from 10.0.0/a/a1 and 9.2.2x | [Release notes](https://docs.broadcom.com/doc/FOS-1001-RN) |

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
