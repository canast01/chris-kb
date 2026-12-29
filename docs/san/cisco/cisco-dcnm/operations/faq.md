---
tags:
  - cisco-dcnm
  - faq
  - operations
description: "Short answers about running Cisco DCNM for SAN after support ended: versions, backups, licenses and the move to Nexus Dashboard."
---
# Cisco DCNM — Frequently Asked Questions

<div class="kb-summary">
Short answers about running DCNM for SAN after support ended.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
q: "Is DCNM still working?" {shape: diamond}
a: "Back it up and limit access"
b: "Manage the switches with SSH"
mv: "Move to Nexus Dashboard"
q -> a: "Yes"
q -> b: "No"
a -> mv
b -> mv
```

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## General

**Q: What DCNM version is recommended?**
A: None. Cisco support for DCNM 11.5 [ended on April 30, 2026](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). Move to [Nexus Dashboard](../../nexus-dashboard/index.md).

**Q: What happens if DCNM stops working?**
A: Hosts keep their storage, because DCNM isn't in the storage path. You lose its alerts, charts and tools. You can still manage each switch with SSH.

**Q: How do I see which version I have?**
A: Look in the web page's help or about box. If you upgraded, clear your browser's cache first, because it can show the old one.

## Configuration

**Q: How do I add a fabric?**
A: Use **Inventory > Discovery > SAN Switches > Add**, with SNMPv3. See [Add a Fabric](procedures.md#add-a-fabric).

**Q: Why isn't my fabric in the SAN Collections list?**
A: Only licensed fabrics appear there. See [Known Issues](common-issues.md#a-fabric-has-no-performance-data).

## Operations

**Q: Should I still upgrade DCNM?**
A: Only if you need 11.5(4) to move to Nexus Dashboard. See [Install and Upgrade](install-upgrade.md#only-upgrade-to-leave).

**Q: How do I restart DCNM?**
A: On an appliance, use `appmgr stop all`, then `appmgr start all`. With two servers, the order matters. See [Restart DCNM](cli-reference.md#restart-dcnm).

**Q: Can I install Linux updates on the appliance?**
A: Don't use `yum` on it. Cisco fixed the appliance with its own update files, and there are no new ones. See [Hardening](../security/hardening.md).

## Troubleshooting

**Q: DCNM and a switch show different things. Which one is right?**
A: Trust the switch. Then [rediscover the fabric](procedures.md#rediscover-a-fabric).

**Q: Can I open a Cisco case for DCNM?**
A: Support has ended. You can still open one for the MDS switches, if they have a contract. See [Escalation](../troubleshooting/escalation.md).

## Backup and Recovery

**Q: How often should I back up DCNM?**
A: Back it up on a schedule that matches how much history you can afford to lose, and before every change. Keep the copy on another server.

**Q: Does a DCNM backup include my zoning?**
A: Don't count on it. The switches hold the real zoning, so [save it from them](backup-restore.md#save-the-zoning-too).

## See also

- [Cisco DCNM — Operations](index.md)
- [Cisco DCNM — Troubleshooting](../troubleshooting/index.md)
