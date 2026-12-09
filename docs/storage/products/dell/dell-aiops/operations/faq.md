---
tags:
  - dell-aiops
  - faq
  - operations
description: "Common questions about Dell AIOps operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Dell AIOps — Frequently Asked Questions

*Applies to: Dell AIOps*

<div class="kb-summary">
Common questions about Dell AIOps operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Dell AIOps — Frequently Asked Questions](../../../../../assets/storage-dell-dell-aiops-operations-faq.svg)

Source for these answers: Dell white paper "Dell AIOps: A Detailed Review" (H15691). Answers that weren't in it
(a Help > About version page, anomaly sensitivity settings, Settings > Analytics, drive-failure predictions with a
14-day window, data moving to a replacement array) were removed.

## General

**Q: Is Dell AIOps the same as CloudIQ?**
A: Yes. CloudIQ was renamed Dell AIOps. The portal is at `https://aiops.dell.com`.

**Q: What version am I on?**
A: It's SaaS: Dell updates it and there is no version to manage. Click the new-features icon on the top menu bar to
see what changed.

**Q: What does it cost?**
A: It's included for systems with a valid ProSupport (or higher) contract. Some features, such as VxRail cluster
updates, are licensed separately.

## Configuration

**Q: How do I add a new system?**
A: Set up secure connect gateway connectivity from the system's own management tool (SC Series and PowerVault are
onboarded on the **Connectivity** page; VMware and switches use the Dell AIOps Collector). Then check that it appears
under **Monitor > Infrastructure**.

**Q: Can I tune anomaly sensitivity or alert thresholds?**
A: The paper describes no such settings. Users control what they're told about: each user subscribes to notifications
in **Admin > Settings > Notifications**, including the health impact level (by default issues of 30 points or more),
and filters systems in **Sites and Systems**.

## Operations

**Q: Can I acknowledge alerts in Dell AIOps?**
A: No. Alerts come from the system and are acknowledged and cleared on the system itself.

**Q: What do the health score colours mean?**
A: Good 95 to 100 (green), Fair 71 to 94 (yellow), Poor 0 to 70 (red). A blue dash means a new system without a score
yet; a gray number means a connectivity problem.

## Backup and recovery

**Q: Is Dell AIOps data backed up?**
A: Dell runs it on Dell Private Cloud, which the paper describes as highly available and fault-tolerant with a 4-hour
disaster recovery SLO. For retention, check Dell's documentation and your contract. Keep your own copies of any
reports you need (export PDF or CSV).
