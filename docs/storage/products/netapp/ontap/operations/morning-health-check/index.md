---
tags:
  - netapp
  - ontap
  - health-checks
  - operations
search:
  boost: 1.5
description: "The morning check for ONTAP: a short list of commands, and the values that need action."
---
# ONTAP Morning Health-Check Runbook

<div class="kb-summary">
Eight short checks, in the order of importance. They only read.

*Applies to: ONTAP 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Nodes healthy?"
b: "Any alerts?"
c: "Space and volumes\nOK?"
d: "Done: write it down"
s: "Stop and look\ninto it"
a -> b: "yes"
b -> c: "no"
c -> d: "yes"
a -> s: "no"
b -> s: "yes"
c -> s: "no"
```

## Before you begin

- **Access:** sign in to the cluster address with SSH. The `readonly` role is enough
- **Upgrade running?** Then some of this looks wrong for a while. Ask first

## Run This Routine

| Step | Command | Good |
|---|---|---|
| 1. Nodes | `cluster show` | *Health* is `true` for every node |
| 2. Partners | `storage failover show` | *Takeover Possible* is `true` for every node |
| 3. Alerts | `system health alert show` | No entries. If there's one, read its *Corrective Actions* |
| 4. Local tiers | `storage aggregate show -fields state,percent-used` | `online`, and below 85% |
| 5. Volumes | `volume show -state !online` | No entries |
| 6. Full volumes | `volume show -percent-used >85 -fields percent-used,available` | No entries that are new |
| 7. Disks | `storage disk show -broken` | No entries |
| 8. Replication | `snapmirror show -fields healthy,lag-time` | *Healthy* is `true`, and the lag is what you expect |

Then look at what happened since yesterday:

```bash
event log show -severity EMERGENCY|ALERT|ERROR -time >1d
system node autosupport history show
```

**About the numbers:** 85% is an example, not a NetApp limit. ONTAP itself warns when a volume is 95% full (*nearly full*) and 98% full. That's late if you have to order disks.

**About the lag:** it grows until the next transfer, and then drops. With one transfer per hour, 50 minutes is normal. Three hours means that transfers are missing.

## What to Do

| You see | Do this |
|---|---|
| A node isn't healthy, or takeover isn't possible | Stop other work on this cluster. Call NetApp if you don't know why |
| One broken disk | [Replace it](../../troubleshooting/common-issues.md#a-disk-failed). Check that a spare took over |
| Local tier too full | [Free or add space](../../troubleshooting/common-issues.md#a-local-tier-aggregate-is-full). Thin volumes can stop writing when it's full |
| Replication not healthy | [SnapMirror common issues](../../../snapmirror/operations/common-issues.md) |
| AutoSupport not sent | [AutoSupport doesn't arrive](../../troubleshooting/common-issues.md#autosupport-doesnt-arrive) |

## Verify

- All eight commands gave an answer
- Each finding has a ticket, or a known reason

## See also

- [Health Checks](../health-checks.md)
- [Scripts](../scripts.md)
- [Common Issues](../../troubleshooting/common-issues.md)
