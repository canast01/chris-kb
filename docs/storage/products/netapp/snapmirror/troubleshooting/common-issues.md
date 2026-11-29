---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "Common SnapMirror problems, what to check, and how to avoid losing data."
---
# SnapMirror — Common Issues

<div class="kb-summary">
Common SnapMirror problems, what to check, and how to avoid losing data.

*Applies to: SnapMirror*
</div>
![SnapMirror — Common Issues](../../../../../assets/storage-netapp-snapmirror-troubleshooting-common-issues.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## Diagnostic Flow

First find out which copy has the latest data. Save the output below before you make any
changes, then use the table.

```bash
# Destination cluster
snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,last-transfer-error
snapmirror show-history
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

## Common Issues Reference

| Symptom | Check first | What to do |
|---|---|---|
| `Broken-off` | Which copy has the latest data, and whether clients are using it | **Don't resync yet.** Follow the [resync steps](../../operations/procedures/#resync-procedure) only after the application owner agrees |
| Lag is above your RPO | Last error, schedule, throttle, network and free space | Fix the cause, then run an update. Don't resync just to lower lag |
| A transfer looks stuck | Whether the status or progress changes over time. `Preparing` can take a long time | Don't abort it just because it's slow. Save the details and ask NetApp Support |
| The destination is full | Volume and aggregate space, and the retention rules | Add space or follow your retention policy. **Don't delete `snapmirror*` snapshots** |
| There's no common snapshot | Snapshots on both volumes | Keep both copies. **Resync will fail**, and initializing copies everything, so ask NetApp Support |
| The destination volume isn't type DP | Whether it contains data you need | Create a **new** DP volume. Don't delete the existing one to clear the error |
| Synchronous replication is `OutOfSync` | Last error, network and latency. Latency must be 10 ms or less | Fix the cause and check that it returns to `InSync`. Until then, you don't have zero-RPO protection |
| The Mediator is unreachable | `snapmirror mediator show` on both clusters, and TCP 31784 | Fix the connection. **Automatic failover may not work.** Don't remove the Mediator during an incident |
| An SVM update fails | Last error, and the differences between the SVMs | Fix the error before you update again |

Sources: [resync](https://docs.netapp.com/us-en/ontap/data-protection/resynchronize-relationship-task.html), [command reference](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html)

---

## Verify resolution

- The relationship is healthy, and its state matches its policy type
- A scheduled update has succeeded, and lag is within your RPO

---

## See also

- [Snapmirror — Diagnostics](../diagnostics/)
- [Snapmirror — Escalation](../escalation/)
- [Snapmirror — Health Checks](../../operations/health-checks/)
