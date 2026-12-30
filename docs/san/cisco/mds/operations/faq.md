---
tags:
  - cisco-mds
  - faq
  - operations
description: "Short answers about Cisco MDS versions, VSANs, NPIV, zones, upgrades, backups and slow storage."
---
# Cisco MDS — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
q: "Your\nquestion"
f: "Short answer\non this page"
p: "Steps in\nProcedures"
t: "Problem in\nTroubleshooting"
q -> f
f -> p
f -> t
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


## Versions

**Q: Which version should I run?**
A: **9.4(5a)**. It fixes [serious security holes](../release-notes.md) from October 2026. Cisco's recommended page still named 9.4(5) in August, before the advisory.

**Q: Should I move to 9.5(1)?**
A: It's from December 2026, and new. The advisory doesn't say whether it has the October fixes, so ask Cisco first.

**Q: Can I upgrade without stopping traffic?**
A: Often, if your [path](install-upgrade.md#1-find-your-path) is supported. Some BIOS and EPLD updates still need an outage. `show install all impact` tells you before you start.

**Q: Which switches lose support soon?**
A: The 9396S on 30 June 2027, the 9148S on 31 August 2028, and the 9250i on 31 December 2028.

## VSANs and Zones

**Q: Can I use VSAN 1?**
A: Cisco advises against it for production. Create your own, with different numbers in fabric A and fabric B.

**Q: What's the difference between a VSAN and a zone?**
A: A VSAN is a separate virtual fabric. A zone is a list of devices, inside one VSAN, that may talk to each other.

**Q: Why must I activate a zoneset?**
A: You edit the full zoneset. The switch only uses the active one. In enhanced mode, you also commit.

**Q: Does enhanced zoning block devices that aren't in a zone?**
A: No. That's the **default zone** policy. Deny is the normal setting. Check it with `show zone status`.

**Q: Should each zone have one host port?**
A: Yes, one host port with its storage ports. With smart zoning, a zone can have more hosts, because they can't reach each other.

**Q: Can I put back one zone without restoring everything?**
A: Yes. Create it again from the saved output. See [Put Back One Zone](backup-restore.md#put-back-one-zone).

## Ports

**Q: How do I turn on NPIV?**
A: `feature npiv`, for the whole switch. The port needs no special mode. **Don't type `feature npv`**, because it erases the switch.

**Q: Two switches show "Domain overlap". What now?**
A: They use the same domain ID, so the link is isolated. Leave the link down, and change the number of the **new** switch while it's unplugged. See [Isolated links](../troubleshooting/common-issues.md#a-link-between-switches-is-isolated).

**Q: How many cables can a port channel have?**
A: Up to 16. Use at least two.

## Daily Work

**Q: How often should I back up?**
A: Every night, and before every change. The [script](scripts.md#back-up-the-settings) does it from a server.

**Q: Storage is slow. Where do I start?**
A: Look for growing **TxWait** and CRC errors, on both the host port and the links. See [Storage Is Slow](../troubleshooting/common-issues.md#storage-is-slow).

**Q: Is one login enough for everyone?**
A: No. With personal accounts, `show accounting log` tells you who changed what. See [Authentication](../security/authentication.md).
