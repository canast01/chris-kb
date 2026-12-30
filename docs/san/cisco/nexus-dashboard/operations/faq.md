---
tags:
  - san
  - operations
description: "Short answers about Nexus Dashboard 4.3.1: DCNM, NDFC, node counts, outages, upgrades, backups and access for storage teams."
---
# Cisco Nexus Dashboard — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
a: "DCNM"
b: "NDFC"
c: "Nexus Dashboard 4.x"
a -> b: "replaced by"
b -> c: "now part of"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.


## General

**Q: Is Nexus Dashboard the same as DCNM or NDFC?**

A: It replaces them. DCNM became Fabric Controller (NDFC), and from 4.1.1 that's a part of Nexus Dashboard.

**Q: Do hosts lose storage when it stops?**

A: No. Storage traffic goes through the switches, not through Nexus Dashboard.

**Q: Which version should we run?**

A: 4.3.1.175 or later. Everything older has [critical security holes](../release-notes.md).

**Q: How do I see my version?**

A: Log in to a node as `rescue-user`, and run `acs version`.

## Size

**Q: One node or three?**

A: Three for production. With one node, nothing takes over when it fails.

**Q: Can I add nodes later?**

A: Standby nodes, yes. **Secondary nodes, no.** You choose those when you install the cluster.

**Q: How many switches can it manage?**

A: For SAN, up to 80 with one node and 160 with three. It depends on the type of node, and on SAN Insights. See [How big?](../architecture/design-standards.md#how-big)

## Upgrades and Backups

**Q: Can I go back after an upgrade?**

A: No. See [Install and Upgrade](install-upgrade.md).

**Q: Can I restore a 3.2 backup to 4.3.1?**

A: No. The version must be exactly the same.

**Q: We lost the encryption key. What now?**

A: Nobody can open that backup, also not Cisco. Make a new one today, and put its key in your vault.

## Daily Work

**Q: Why doesn't my zone work?**

A: Usually the zoneset wasn't activated, or the change wasn't committed. Look at **Analyze > Active Zones**.

**Q: Can I still use the command line on the switches?**

A: Yes. Nexus Dashboard reads the inventory again every 5 minutes. But don't change the same thing in both places at once.

**Q: Can I use `kubectl` to repair something?**

A: No. Only look with it. Changes can destroy the cluster.
