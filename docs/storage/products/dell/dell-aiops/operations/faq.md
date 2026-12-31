---
tags:
  - dell-aiops
  - faq
  - operations
description: "Common questions about Dell AIOps operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# Dell AIOps — Frequently Asked Questions

*Applies to: Dell AIOps (formerly CloudIQ)*

<div class="kb-summary">
Common questions about Dell AIOps operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![Dell AIOps — Frequently Asked Questions](../../../../../assets/storage-dell-dell-aiops-operations-faq.svg)

Source for these answers: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026).

## General

**Q: Is Dell AIOps the same as CloudIQ?**
A: Yes. CloudIQ became APEX AIOps Infrastructure Observability in 2024, and Dell AIOps in 2025. The address is
`https://aiops.dell.com`. Some storage systems still show an older name in their settings.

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
under **Monitor > Infrastructure**. The steps for each type are on the [Deploy](../deploy/index.md#turn-on-cloud-monitoring) page.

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

**Q: A system says "Lost Connection". What does it mean?**
A: It has stopped sending data to Dell AIOps. It may still be working, or it may have a real fault that nobody can see.
Check the system itself first, then follow [Diagnostics](../troubleshooting/diagnostics.md).

**Q: A system has disappeared. Why?**
A: Check its contract first: systems with an expired contract are removed from the normal views. Then check your own
filters in **Admin > Settings > Sites and Systems**.

**Q: It says storage will be full soon. Where do I start?**
A: Look at what is growing, and whether it's a one-off. See [Capacity](../insights/index.md#capacity). Ordering new
hardware takes time, so talk to your Dell account team early.

**Q: Can Dell AIOps change my storage?**
A: The normal pages mostly show and advise. Some features do make changes: PowerEdge and VxRail updates, and
[AI Recommendations](../recommendations/index.md#ai-recommendations) for PowerStore. They need extra rights and a confirmation.

## Backup and recovery

**Q: Is Dell AIOps data backed up?**
A: Dell runs it on Dell Private Cloud, which the paper describes as highly available and fault-tolerant with a 4-hour
disaster recovery SLO. It keeps up to 2 years of history, with less detail for older data. See
[how long data is kept](../architecture/how-it-works.md#how-long-data-is-kept). Keep your own copies of any reports you
need. For the parts you do need to back up, see [Lifecycle](../lifecycle/index.md#back-up-what-is-yours).
