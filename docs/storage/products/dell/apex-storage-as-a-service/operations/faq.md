---
tags:
  - dell-apex-saas
  - faq
  - operations
description: "Common questions about APEX storage: health, upgrades, capacity, encryption, backups and support."
---
# Dell APEX Storage as a Service — Frequently Asked Questions

<div class="kb-summary">
Common questions about APEX storage: health, upgrades, capacity, encryption, backups and support.

*Applies to: APEX Storage-as-a-Service*
</div>
![Dell APEX Storage as a Service — Frequently Asked Questions](../../../../../assets/storage-dell-apex-storage-as-a-service-operations-faq.svg)

## General

**Q: Which API can I use to check system health?**
A: Dell's AIOps REST API can list systems and their health. See [API Reference](../cli-reference/). The guide used for that page doesn't cover APEX billing or subscriptions.

**Q: Is Dell AIOps the same as CloudIQ?**
A: Dell AIOps is the new name for CloudIQ. Some Dell guides still use the old name.

## Operations

**Q: Does Dell do all the upgrades?**
A: Don't assume so. It depends on your deployment and agreement. Check the tasks in [Install & Upgrade](../install-upgrade/), and ask Dell to confirm them before any upgrade.

**Q: How do I add capacity?**
A: Follow the steps in your Dell agreement, or ask your Dell contact. Confirm the cost, timing and any work needed on your hosts.

**Q: How do I check usage and charges?**
A: Use the reports named in your agreement. Don't work out a bill from array or health data, because it may be measured differently.

## Security

**Q: Is my data encrypted at rest?**
A: Don't assume so. Check the settings and guide for your array, and find out who manages the keys and their backups.

## Troubleshooting

**Q: The health check returned 3. Is the system healthy?**
A: That's unknown. Something failed, or some data is missing or too old. Check the system by hand.

**Q: Where do I start if storage is slow?**
A: Check the host paths, recent changes and the array. Then collect the details in [Diagnostics](../../troubleshooting/diagnostics/). Use the performance targets in your agreement.

## Backup and Recovery

**Q: Are snapshots enough?**
A: No. Keep another copy away from the array, and test restoring it. See [Backup & Restore](../backup-restore/).

---

## See Also

- [Dell APEX Storage as a Service Operations](index.md)
- [Dell APEX Storage as a Service Troubleshooting](../../../../troubleshooting/index.md)
