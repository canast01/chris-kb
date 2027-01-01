---
tags:
  - netapp
  - ontap
  - operations
description: "ONTAP commands that find nothing when a cluster is healthy, what to compare before and after a change, and when to act."
---
# ONTAP — Health Checks

<div class="kb-summary">
Ask only for what is wrong. On a healthy cluster, the answer is empty.

*Applies to: ONTAP 9*
</div>

For the daily look, use the [Morning Check](morning-health-check/index.md). This page is for a full check, such as **before and after a change**.

!!! note "What was checked"
    Commands and options were compared with NetApp's [ONTAP command reference](https://docs.netapp.com/us-en/ontap-cli/index.html). Nothing here was run on a real cluster. **ASA r2** systems (such as ASA A70) work differently, so use NetApp's own pages for them.

## Before you begin

- **Access:** the `readonly` role is enough
- **Risk:** none. These commands only read
- **Compare:** save the output before a change, and compare it afterwards

## Run This Routine

These should all say `There are no entries matching your query.`

```bash
cluster show -health false
system health alert show
storage aggregate show -state !online
storage aggregate show -raidstatus !*normal* -fields raidstatus
volume show -state !online
storage disk show -broken
network interface show -status-oper down
network interface show -is-home false
snapmirror show -healthy false -fields state,status,lag-time,unhealthy-reason
```

**An error isn't a good answer.** If a command fails, that check hasn't been done.

These always show something, so read the lines:

| Command | Good |
|---|---|
| `storage failover show` | *Takeover Possible* is `true`, and *State* says `Connected to` the partner |
| `storage aggregate show-spare-disks` | There are spare disks of each type in use |
| `storage aggregate show -fields percent-used` | Below your own limit, for example 85% |
| `volume show -percent-used >85 -fields percent-used,available` | Only volumes that you know about |
| `system node autosupport history show` | The newest messages say `sent-successful` |
| `event log show -severity EMERGENCY|ALERT|ERROR -time >1d` | Nothing that you can't explain |

## If Something Is Wrong

| You see | Go to |
|---|---|
| A node was taken over | [A node was taken over](../troubleshooting/common-issues.md#a-node-was-taken-over) |
| A broken disk | [A disk failed](../troubleshooting/common-issues.md#a-disk-failed) |
| A full volume or local tier | [A volume is full](../troubleshooting/common-issues.md#a-volume-is-full) |
| An address that's down or not at home | [Address in the wrong place](../troubleshooting/common-issues.md#an-address-is-down-or-in-the-wrong-place) |
| A volume that's offline | **Find out why first.** Someone may have done it on purpose |

**Two problems at once?** Start with the node, then the disks, then space, then replication.

## Verify

- Every command gave an answer, and none an error
- You can explain each line that was shown
- After a change: nothing is new, compared with before

## See also

- [Morning Check](morning-health-check/index.md)
- [Scripts](scripts.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
