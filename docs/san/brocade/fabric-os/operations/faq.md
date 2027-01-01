---
tags:
  - fabric-os
  - faq
  - operations
description: "Short answers about Fabric OS: versions, zoning, firmware, split fabrics, slow storage and backups."
---
# Brocade Fabric OS — Frequently Asked Questions

<div class="kb-summary">
Short answers, with links to the steps.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

## Versions

**Q: Which version should I use?**
A: Look up your **model** on Broadcom's support page, because not every version runs on every switch. Known versions and blockers are in the [Release Notes](../release-notes.md).

**Q: How do I see my version?**
A: `firmwareshow`. Both partitions should show the same one.

**Q: Does an upgrade stop traffic?**
A: Usually not, if you run `firmwaredownload` without options, and one switch at a time. Some steps do. See [Firmware Upgrade](install-upgrade.md).

## Zoning

**Q: How do I add a server?**
A: [Add a Zone](procedures.md#add-a-zone). Make a **new zone for each server port**, and don't add it to the zone of another server.

**Q: What's the difference between `cfgsave` and `cfgenable`?**
A: `cfgsave` only saves. `cfgenable` makes the zoning active in the whole fabric, and saves it too.

**Q: WWN or port numbers in zones?**
A: WWN, in most cases: the device can move to another port. Don't mix both in one zone. On Gen 6 switches, only the start of each session is checked then.

**Q: What happens when no zoning is active?**
A: The *default zone* decides. Check `defzone --show`, and read [Default Zone](../security/hardening.md#default-zone) before you change it.

**Q: Can I restore only one zone from a backup?**
A: No. Make it again with zoning commands, and **don't edit the backup file**.

## Problems

**Q: A link between two switches is `segmented`. Why?**
A: `switchshow` gives the reason next to the port: often the same domain ID, or different zoning. See [The Fabric Has Split](../troubleshooting/common-issues.md#the-fabric-has-split).

**Q: Storage is slow. Is it the SAN?**
A: `mapsdb --show congestion` names slow devices, and `portperfshow -t 10` shows full links. If both look fine, look at the storage and the server.

**Q: How full may a link between switches be?**
A: If **one** link fails, the others must still carry everything. With two links, that means less than half each at busy times. This is a rule of thumb.

## Backups and Security

**Q: How often do I make a backup?**
A: Every week, and before each change. See [Backup and Restore](backup-restore.md).

**Q: How do I check for FIPS?**
A: `seccryptocfg --verify default_fips` compares, and changes nothing. Follow Broadcom's full steps before you apply it, because older tools may stop connecting.

## See also

- [Operations](index.md)
- [Common Issues](../troubleshooting/common-issues.md)
