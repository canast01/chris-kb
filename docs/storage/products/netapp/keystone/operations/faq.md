---
tags:
  - netapp-keystone
  - faq
  - operations
description: "Answers to common Keystone questions about billing, capacity, alerts, performance and data protection."
---
# NetApp Keystone — Frequently Asked Questions

<div class="kb-summary">
Answers to common Keystone questions about billing, capacity, alerts, performance and data protection.

*Applies to: NetApp ONTAP 9.x*
</div>
![NetApp Keystone — Frequently Asked Questions](../../../../../assets/storage-netapp-keystone-operations-faq.svg)

## General

**Q: Where can I check my subscription?**

In NetApp Console, go to **Storage > Keystone > Subscriptions**. In Digital Advisor, go to
**General > Keystone Subscriptions**.

**Q: Which Keystone version do I have?**

Check your order, or turn on the **Keystone version** column in NetApp Console's
Subscriptions list. It's hidden by default. This is the **subscription** version, not the
Collector or ONTAP version. If you have the older Keystone subscription services (version
1), ask your KSM about moving to STaaS. Sources:
[new features](https://docs.netapp.com/us-en/keystone-staas/whats-new.html), [version 1](https://docs.netapp.com/us-en/keystone-staas/subscription-services-v1.html)

## Billing and capacity

**Q: What's the burst limit, and what does burst cost?**

The default limit is 20% above your committed capacity. See
[Usage Reporting](../../usage-reporting/) for other limits and how burst is billed. **Get
your rate in writing**, because NetApp's guide isn't clear about it.

**Q: What does "Above burst limit" mean?**

You've used more than your burst limit. The guides used here **don't say that new data is
blocked**. Check your agreement and contact your KSM. NetApp fixed errors that showed this
status by mistake, including one in Digital Advisor in **March 2026**. If it still looks
wrong, ask NetApp to check. Source: [fixed issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/fixed-issues.html)

**Q: Can I change my capacity or service level?**

You can usually increase capacity, except in the last 90 days unless you're renewing. You
can move to a higher service level, but not a lower one. Some subscriptions can reduce
capacity. See [Lifecycle](../../lifecycle/). Ask your KSM how long it'll take, because the
old two-day promise had no source.

**Q: How do I set up alerts?**

In NetApp Console, go to **Storage > Keystone > Monitoring > Alert monitors**. You need the
**Keystone admin** role to create one. Digital Advisor doesn't have this feature. Source:
[alert monitors](https://docs.netapp.com/us-en/keystone-staas/integrations/monitoring-alert-monitors.html)

## Performance

**Q: What should I do if performance is below target?**

Check the host, network and ONTAP, then compare Digital Advisor's data with
[NetApp's rules](../../service-levels/). **Targets aren't always guarantees.** If you
think one was missed, open a case.

## Backup and Recovery

**Q: Does Keystone back up my data?**

**Don't assume it does.** Check your agreement, keep a separate backup and test restores.
See [Backup & Restore](../backup-restore/).

**Q: Can I restore from a snapshot?**

If one is available, use the steps for your storage system and backup software. **Some
restores overwrite newer data**, so protect the current data and get the owner's approval
first. If possible, restore to another location.

---

## See also

- [NetApp Keystone Operations](index.md)
- [NetApp Keystone Troubleshooting](../troubleshooting/index.md)
