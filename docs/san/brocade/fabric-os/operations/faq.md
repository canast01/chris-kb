---
tags:
  - fabric-os
  - faq
  - operations
description: "Common questions about Brocade Fabric OS operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Brocade Fabric OS — Frequently Asked Questions

*Applies to: Brocade FOS 9.x*

<div class="kb-summary">
Common questions about Brocade Fabric OS operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Brocade Fabric OS — Frequently Asked Questions](../../../../assets/san-brocade-fabric-os-operations-faq.svg)

## General

**Q: What Fabric OS version is recommended for new deployments?**
A: FOS 9.2.x is the current recommended release for Gen 7 (64G) switches. For Gen 6 (32G), FOS 8.2.x. Check with `version` CLI command on the switch.

**Q: How do I check the current Brocade Fabric OS version?**
A: `version`

## Configuration

**Q: What is the default zoning mode and when should it change?**
A: Fabric OS checks zoning **in hardware, for both WWN and port zones**. On Gen 6 switches, don't mix the two kinds in one zone, because the switch then checks only the start of each session. The default zone is a separate setting. See [Default Zone](../security/hardening.md#default-zone) before you change it, because it can cut off storage.

**Q: How do I enable FIPS mode on Fabric OS?**
A: Fabric OS 9.2 has a ready-made FIPS set of settings, `default_fips`, for `seccryptocfg`. Compare your switch with `seccryptocfg --verify default_fips`, which changes nothing. Follow Broadcom's full FIPS steps before you apply it, because older tools may stop connecting.

## Operations

**Q: How do I perform a non-disruptive firmware upgrade on a Brocade switch?**
A: Run `firmwaredownload` without `-s`, and upgrade one switch at a time. By default, directors update both CPs in turn to avoid disruption, which needs working High Availability (`hashow`). `-s` is single-CP mode, not a "non-disruptive" option. See [firmwareDownload](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/firmwareDownload_922.html).

**Q: What is the correct procedure to add a new host to an existing zone?**
A: Get the host HBA WWN with `nsshow`. Add to the zone: `zoneadd "zonename","<wwn>"`. Save config: `cfgsave`. Enable: `cfgenable configname`. Verify with `zoneshow`.

## Troubleshooting

**Q: Switch shows 'E_Port Isolated' on an ISL. What does it mean?**
A: The ISL is isolated due to a fabric parameter mismatch (e.g., BB credit, speed, or domain ID conflict). Check `islshow` and `errdump`. Common causes: speed mismatch, duplicate domain IDs, or incompatible fabric parameters.

**Q: FC fabric throughput degraded — where do I start?**
A: Run `mapsdb --show congestion` to find slow devices and busy ports, and `portperfshow` to see traffic on each port. Look for SCSI timeouts in host logs. Check ISL utilisation — add ISLs if above 70% sustained.

## Backup and Recovery

**Q: How often should I back up Fabric OS switch configuration?**
A: Weekly via `configupload` to a SFTP server. Back up before any firmware upgrade or zoning change. Store named configs with date stamps. Test restore on a lab switch annually.

**Q: Can I restore a single zone without a full configuration restore?**
A: Don't edit an exported file by hand. Broadcom warns that this skips safety checks and can cause unpredictable behavior. Make the changes with zoning commands such as `zonecreate` and `zoneadd` instead. See [configUpload](https://techdocs.broadcom.com/us/en/fibre-channel-networking/fabric-os/fabric-os-commands/9-2-x/Fabric-OS-Commands/configUpload_922.html).

## See Also

- [Brocade Fabric OS Operations](index.md)
- [Brocade Fabric OS Troubleshooting](../troubleshooting/index.md)
