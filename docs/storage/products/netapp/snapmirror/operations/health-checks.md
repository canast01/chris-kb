---
tags:
  - netapp
  - operations
description: "How to check SnapMirror state, health, lag and missing relationships."
---
# SnapMirror — Health Checks

<div class="kb-summary">
How to check SnapMirror state, health, lag and missing relationships.

*Applies to: SnapMirror*
</div>
![Daily Checks](../../../../../assets/storage-netapp-snapmirror-hc-daily-checks.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## Run This Routine

![Health Check](../../../../../assets/storage-netapp-snapmirror-hc-health-check.svg)

Run these on every **destination** cluster. `snapmirror show` lists relationships whose
destination is there. To list destinations for a **source** cluster's volumes, run
`snapmirror list-destinations` on that cluster.

```bash
# On the destination cluster. Start with the FULL list.
snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,policy-type,schedule

# Then look for problems
snapmirror show -healthy false
snapmirror show -state Broken-off
snapmirror show -fields last-transfer-error,last-transfer-end-timestamp

# The last 24 hours of operations
snapmirror show-history
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

1. **Compare the full list with your records.** A deleted relationship won't appear in
   any search for problems.
2. Check that each **mirror state** matches its policy type.
3. Look into every `healthy: false`. It means a scheduled transfer was missed or a manual
   update failed. **`healthy: true` doesn't mean that lag is within your RPO.**
4. Compare each lag time with that relationship's RPO. If lag is missing, treat it as
   **unknown**, not zero.
5. Look for anything that's still `Quiesced` by mistake.

For an automatic check, use [snapmirror_health.py](../scripts/).

!!! warning "Old checks that don't work"
    `Broken-off` is a mirror **state**, so search with `-state`. NetApp's command reference
    doesn't list `-relationship-status` or `-health`. If a command fails, it hasn't shown
    that everything is healthy.

## Relationship States

![Relationship States](../../../../../assets/storage-netapp-snapmirror-hc-relationship-states.svg)

| Mirror state (`-state`) | Meaning |
|---|---|
| `Uninitialized` | The first copy hasn't been made |
| `Snapmirrored` | Ready to receive updates |
| `Broken-off` | The destination is writable and isn't receiving updates |

| Status (`-status`) | Meaning |
|---|---|
| `Idle` | No transfer is running, and future transfers are allowed |
| `Transferring` | A transfer is running |
| `Quiescing` | A transfer is finishing, and future transfers are off |
| `Quiesced` | No transfer is running, and future transfers are off |
| `InSync` / `OutOfSync` | Status of synchronous and active sync relationships |

These are the common values.
[See the full list](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html).

## Lag Time

![Lag Time](../../../../../assets/storage-netapp-snapmirror-hc-lag-time.svg)

Lag is the time since the **exported snapshot was created**, not since the last transfer
finished. Your RPO sets the limit, so this page doesn't give fixed limits.

## Active sync Mediator

```bash
# On both clusters. Expected: connection status "connected" and quorum status "true"
snapmirror mediator show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-mediator-show.html
```

---

## Verify

- The full list matches your records, and you've looked into every problem or unknown result
- Every lag time is within its relationship's RPO

---

## See also

- [Active Sync](../active-sync/)
- [Snapmirror — Procedures](../procedures/)
- [Snapmirror — CLI Reference](../cli-reference/)
- [Snapmirror — Common Issues](../../troubleshooting/common-issues/)
