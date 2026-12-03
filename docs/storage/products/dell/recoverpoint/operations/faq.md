---
tags:
  - dell-recoverpoint
  - faq
  - operations
description: "Common questions about Dell RecoverPoint operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Dell RecoverPoint — Frequently Asked Questions

*Applies to: Dell EMC Storage*

<div class="kb-summary">
Common questions about Dell RecoverPoint operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Dell RecoverPoint — Frequently Asked Questions](../../../../../assets/storage-dell-recoverpoint-operations-faq.svg)

## General

**Q: What RecoverPoint version is recommended?**
A: For RecoverPoint for Virtual Machines, the newest release on Dell's Info Hub (KB 000376653) is 6.0.3. For RecoverPoint (classic), check Dell's support site for the current release. Check the installed version with `get_versions` in the CLI.

**Q: How do I check the current Dell RecoverPoint version?**
A: Run `get_versions` in the RecoverPoint CLI (`ssh <rpa-cluster-mgmt-ip> -l admin`).

## Configuration

**Q: What is the default journal size and when should it change?**
A: Default journal size is 10% of protected volume size. Increase for longer RPO windows or high-change-rate workloads. Under-sized journals cause journal overflow, which forces a full sweep (similar to a full resync).

**Q: How do I enable bookmark-based recovery in RecoverPoint?**
A: A bookmark names a point in time that you can test or recover to. In the RP4VMs CLI, run `bookmark_image groups=<cg_name> bookmark=<name>` (Dell's CLI guide). For RecoverPoint (classic), see Dell's Administrator's Guide for your version.

## Operations

**Q: How do I upgrade RecoverPoint Appliances without disrupting replication?**
A: Classic RecoverPoint is upgraded with RecoverPoint Deployment Manager. For RP4VMs, upgrade the vRPA clusters first, then the splitter and JAM VIBs. Follow Dell's upgrade guide and release notes for your version, and check that every group is replicating normally afterwards.

**Q: What is the correct procedure to add a new volume to an existing consistency group?**
A: In Unisphere for RecoverPoint, select **Protection > Manage Protection**, select the group, open the **Replication Sets** tab and click **Add Replication Sets**. Follow the wizard.

## Troubleshooting

**Q: RecoverPoint shows 'Journal overflow'. What does it mean?**
A: The journal volume is full — incoming writes exceed journal capacity faster than they can be applied to the replica. Increase journal size, reduce protected volume write rate, or reduce RPO target. Overflow forces a full resync.

**Q: Replication lag is increasing — where do I start?**
A: Check WAN bandwidth between RPA clusters. Review journal utilisation. Check RPA CPU and memory. Reduce replication traffic with compression (enabled by default). Throttle non-critical CGs during peak hours.

## Backup and Recovery

**Q: How often should I back up RecoverPoint configuration?**
A: Dell's guides used here don't describe a configuration export. Before any change, record the settings (`get_system_settings` and `get_group_settings` in the CLI) and keep the RPA network configuration in your runbook.

**Q: Can I perform a partial failover for a single volume in a consistency group?**
A: RecoverPoint fails over consistency groups as a unit to maintain write-order fidelity. To fail over a single volume, it must be in its own consistency group. Review CG design before incident — splitting CGs later requires a full resync.

## See Also

- [Dell RecoverPoint Operations](index.md)
- [Dell RecoverPoint Troubleshooting](../../../../troubleshooting/index.md)
