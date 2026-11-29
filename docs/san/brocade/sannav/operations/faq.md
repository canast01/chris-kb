---
tags:
  - sannav
  - faq
  - operations
description: "Common questions about Brocade SANnav operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Brocade SANnav — Frequently Asked Questions

*Applies to: Brocade FOS 9.x*

<div class="kb-summary">
Common questions about Brocade SANnav operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Brocade SANnav — Frequently Asked Questions](../../../../assets/san-brocade-sannav-operations-faq.svg)

## General

**Q: What SANnav version is recommended?**
A: Check Broadcom's support and compatibility pages for your switches. As of 2026-11-29, the newest release notes we checked were for [3.0.1](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes). SANnav 3.0.x uses Podman and the `sannavcc` menu. To see your version, use **About SANnav**.

**Q: How do I check the current Brocade SANnav version?**
A: `sannav --version`

## Configuration

**Q: What is the default performance polling interval and when should it change?**
A: Default is 60 seconds. Reduce to 30 seconds for high-density environments where you need tighter visibility into congestion events. Increasing to 300 seconds reduces database growth for large fabrics.

**Q: How do I enable SANnav Flow Vision for latency monitoring?**
A: Flow Vision is enabled per-fabric under Fabric → Flow Vision → Enable. Requires FOS 8.2.1+ on monitored switches. Generates per-flow latency metrics visible in SANnav dashboards.

## Operations

**Q: How do I upgrade SANnav without losing historical data?**
A: Check the supported path first: 2.4.0, 2.4.0a and earlier must go to 3.0.0 before 3.0.1. **2.4.0b, and some patches released later, can't be upgraded to 3.0.x yet**, so check before you install a patch. Make a backup with the history options selected, then follow the install guide and `sannavcc`. See the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes).

**Q: What is the correct procedure to add a new fabric to SANnav?**
A: Navigate to Fabrics → Add Fabric. Provide the seed switch IP and credentials. SANnav discovers the entire fabric via SNMP and REST. Verify all switches appear under the fabric view within 5 minutes.

## Troubleshooting

**Q: SANnav shows 'Switch Not Reachable'. What does it mean?**
A: SANnav cannot reach the switch via management IP. Check network connectivity, SNMP community strings, and firewall rules (port 161/UDP, 443/TCP). Verify the switch management IP matches what SANnav has configured.

**Q: SANnav UI is slow — where do I start?**
A: Check SANnav server resource usage (`docker stats`). Increase JVM heap if under-allocated. Review the number of discovered switches — very large fabrics (500+ switches) require the large-deployment sizing. Purge old performance data.

## Backup and Recovery

**Q: How often should I back up SANnav?**
A: Broadcom recommends a full backup every week. Schedule it in **SANnav > Services > SANnav Backup**, keep copies on another server, and test a restore. See [Backup and Restore](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24521918/v26349434.html).

**Q: Can I restore SANnav to a previous version if an upgrade fails?**
A: Only on a server with the **same SANnav version, build and CSI patches** as the backup. A pre-upgrade backup can't be restored to the new version. Plan how you'd rebuild the old version before you upgrade. See [Broadcom's restore steps](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v24521918/v26349434/v26349490.html).

## See Also

- [Brocade SANnav Operations](index.md)
- [Brocade SANnav Troubleshooting](../troubleshooting/index.md)
