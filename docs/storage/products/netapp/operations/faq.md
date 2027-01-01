---
tags:
  - netapp
  - operations
  - storage
description: "Short answers about NetApp systems: new product names, versions, risks, tiering and disaster recovery."
---
# NetApp — Questions

<div class="kb-summary">
Short answers to questions about all your NetApp systems together. For ONTAP itself, see its own questions page.

*Applies to: NetApp ONTAP, NetApp Console and Digital Advisor*
</div>

## Names

**Q: Where are BlueXP and Active IQ?**

They have new names:

| Old | New |
|---|---|
| BlueXP | [NetApp Console](https://docs.netapp.com/us-en/console-family/), since October 2025 |
| Active IQ Digital Advisor | [Digital Advisor](https://docs.netapp.com/us-en/active-iq/) |
| BlueXP disaster recovery | [NetApp Disaster Recovery](https://docs.netapp.com/us-en/data-services-disaster-recovery/) |

**Active IQ Unified Manager** is something else: it runs in your own data centre and watches your clusters.

## Overview

**Q: How do I see all my systems and their versions?**

In **Digital Advisor**. It knows every system that sends AutoSupport messages. On a single cluster, type `version`.

**Q: A system is missing. Why?**

It probably doesn't send AutoSupport. On the cluster:

```bash
system node autosupport show -fields state,transport
system node autosupport invoke -node * -type test -message "test"
system node autosupport history show
```

**Q: Should I turn AutoSupport off for security?**

No. NetApp then can't warn you about risks, or send a new disk by itself. If the cluster can't reach the internet, send it through a proxy.

## Updates

**Q: In which order do I update?**

1. Check the versions in the [Interoperability Matrix](https://imt.netapp.com/matrix/): ONTAP, SnapCenter, the VMware tools and your hosts must fit together.
2. Update what the matrix says first. Often it's the management tools, because they must know the new ONTAP.
3. With SnapMirror, the **target** cluster usually goes first.
4. Then ONTAP. See [ONTAP — Install & Upgrade](../ontap/operations/install-upgrade.md).

**Q: How often?**

Look for new patches every month. Install security fixes soon, and other patches a few times a year.

## Risks

**Q: Digital Advisor shows a risk. What do I do?**

Open it. It says which systems it affects, and how to fix it. Start with *Critical* and *High*. Many disappear with an update.

**Q: What should I check, and when?**

| When | What |
|---|---|
| Each day | Alarms, full volumes, SnapMirror that is behind |
| Each month | Risks in Digital Advisor, free space, backups that failed |
| Each year | Support contracts, licences, a real restore test |

## Cloud and Disaster Recovery

**Q: What is tiering?**

ONTAP moves data that nobody reads to cheap object storage. The files stay where they are for the users. It's called **FabricPool**, and it needs a local tier of SSDs. **It isn't a backup:** without the object storage, that data can't be read.

**Q: Can NetApp Console switch to the other site after a disaster?**

Yes, with *NetApp Disaster Recovery*. It works for VMware machines on ONTAP, and for Kubernetes. It needs a subscription. For everything else, use SnapMirror. See [SnapMirror](../snapmirror/index.md).

Test the switch twice a year.

## See also

- [NetApp — Operations](index.md)
- [ONTAP — Questions](../ontap/operations/faq.md)
- [Support Cases](support-cases/index.md)
