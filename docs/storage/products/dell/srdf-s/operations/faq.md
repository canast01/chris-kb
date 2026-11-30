---
tags:
  - dell-srdf-s
  - faq
  - operations
description: "Common questions about Dell SRDF/S (Synchronous Replication) operations, configuration, and troubleshooting. For step-by-step procedures, see the..."
---
# Dell SRDF/S (Synchronous Replication) — Frequently Asked Questions

*Applies to: Dell EMC Storage*

<div class="kb-summary">
Common questions about Dell SRDF/S (Synchronous Replication) operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

![Dell SRDF/S (Synchronous Replication) — Frequently Asked Questions](../../../../../assets/storage-dell-srdf-s-operations-faq.svg)

## General

**Q: How do I verify SRDF/S replication is synchronised?**
A: Via Unisphere: Storage → SRDF → SRDF Groups → check pair state is 'Synchronized'. Via SYMCLI: `symrdf -g <rdf_group> query` — R1 and R2 should show '==' (synchronized). Any other state indicates a problem.

**Q: How do I check the current Dell SRDF/S (Synchronous Replication) version?**
A: `symrdf -g <rdf_group> query`

## Configuration

**Q: What is the maximum recommended RTT for SRDF/S and when should SRDF/A be used instead?**
A: SRDF/S requires RTT < 10ms for acceptable host I/O latency (every write waits for R2 acknowledgement). For RTT > 10ms, use SRDF/A (asynchronous) instead. Use `ping -c 100 <R2-ip>` to measure RTT.

**Q: How do I enable SRDF/S Adaptive Copy mode for planned maintenance?**
A: **Don't use it just to avoid a delay.** Dell says adaptive copy disk mode can't fully protect against data loss, and R2 might not have a dependent-write consistent copy. Dell recommends it for the bulk of a copy, then switching to synchronous mode. Get help from Dell Support.

## Operations

**Q: How do I suspend SRDF/S for array maintenance without data loss?**
A: **Switching to async doesn't prevent data loss.** R2 is then normally behind R1. Suspending also leaves R2 behind if R1 keeps changing. Agree the risk with the app owners, and follow Dell's steps for your exact change.

**Q: What is the correct procedure to add new volumes to an SRDF/S group?**
A: A new pair's first copy can **erase its target**. Prove that R2 has no data you need, then follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide. `addpair` isn't in Dell's 10.4 SRDF guide.

## Troubleshooting

**Q: SRDF/S shows 'R2 Not Ready'. What does it mean?**
A: **Don't fail over because of this status alone.** Check both arrays, the full pair state, the hosts and which copy has the right data. Then follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change).

**Q: SRDF/S is adding significant write latency — where do I start?**
A: Measure RTT to the R2 array (`ping`). SRDF/S adds approximately 2x RTT to every write. If RTT is >5ms, consider switching to SRDF/A. Check RDF port utilisation — congested ports increase latency. Review WAN QoS configuration.

## Backup and Recovery

**Q: How often should I back up SRDF/S RDF group configuration?**
A: Keep a protected record of the setup, and update it after each change. **R2 isn't a backup.** It can copy deleted or damaged data. Keep a separate, tested backup.

**Q: How do I perform a planned failover to the SRDF/S replica site?**
A: Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your setup. Failover **might not block R1** if its array isn't working, and a failback in the **wrong direction can destroy the newest data**.

## See Also

- [Dell SRDF/S (Synchronous Replication) Operations](index.md)
- [Dell SRDF/S (Synchronous Replication) Troubleshooting](../../../../troubleshooting/index.md)
