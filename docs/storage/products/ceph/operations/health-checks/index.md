---
tags:
  - ceph
  - operations
description: "A daily Ceph check, what the common warnings mean, how full the disks are, and how to follow a recovery."
---
# Ceph — Health Checks

<div class="kb-summary">
Is the cluster healthy? Three commands every day, and what to do with a warning.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

a: "ceph health detail" {shape: diamond}
b: "Done"
c: "Is any data\nunavailable or\nan OSD full?" {shape: diamond}
d: "Urgent: call now.\nDon't restart or\ndelete anything"
e: "Look up the warning\nin the table"

a -> b: "HEALTH_OK"
a -> c: "anything else"
c -> d: yes
c -> e: no
```

## Before you begin

- You need a server with the `ceph` command, or run `cephadm shell` first
- All checks on this page only read, except in the part about [slowing down recovery](#slow-down-or-speed-up-recovery)
- `HEALTH_OK (muted: ...)` isn't fully healthy: someone has hidden a warning

## Run This Routine

```bash
ceph health detail
ceph -s
ceph osd df tree
```

| Look at | Good |
|---|---|
| Health | `HEALTH_OK`, and nothing muted |
| Monitors | All in `quorum` |
| OSDs | The same number for total, `up` and `in` |
| PGs | All `active+clean`. `scrubbing` is normal too |
| Fullest OSD | Below 85% |

To run it automatically, use [`ceph-health-check.sh`](../scripts/index.md#ceph-health-checksh). Let it alert on exit code 2 **and** 3: code 3 means that the check itself failed.

## What a warning means

| Code | Meaning | Do this first |
|---|---|---|
| `PG_AVAILABILITY` | **Some data can't be reached** | Urgent. Find the OSDs that are down. Don't delete anything |
| `OSD_FULL` | **Writing has stopped** | Urgent. See [OSD full](../../troubleshooting/common-issues/index.md#an-osd-is-full) |
| `MON_DOWN` | A monitor is down | Bring it back before another one fails |
| `OSD_DOWN` | An OSD is down | See [OSD down](../../troubleshooting/common-issues/index.md#an-osd-is-down) |
| `PG_DEGRADED` | Some data has too few copies | Normal while Ceph recovers. Check that the number goes down |
| `PG_DAMAGED`, `OSD_SCRUB_ERRORS` | Copies aren't the same | Find out why [before you repair](../procedures/index.md#repair-an-inconsistent-pg) |
| `OSD_NEARFULL` | An OSD is over 85% | Plan more disks. Check if one OSD is much fuller than the rest |
| `POOL_NO_REDUNDANCY` | A pool has **only 1 copy** | Ask the owner. One failed disk loses this data |
| `SLOW_OPS` | Requests wait too long | See [Slow](../../troubleshooting/common-issues/index.md#the-cluster-is-slow) |
| `MON_CLOCK_SKEW` | Clocks differ | Repair the time synchronization |
| `MON_DISK_LOW` | A monitor has less than 30% free disk space | Find what fills the disk. **Don't delete files under `/var/lib/ceph`** |
| `OSDMAP_FLAGS`, `OSD_FLAGS` | Someone turned something off, such as `noout` or `noscrub` | Ask who did it. Turn it on again when the work is done |
| `PG_NOT_SCRUBBED`, `PG_NOT_DEEP_SCRUBBED` | Ceph is late with checking the data | Look for `noscrub`, for OSDs that are down, and for a heavy load |
| `LARGE_OMAP_OBJECTS` | One very large index, often of an S3 bucket | Find the bucket in the log. More PGs [don't solve this](https://docs.ceph.com/en/latest/rados/operations/health-checks/) |
| `RECENT_CRASH` | A part of Ceph has crashed | `ceph crash ls`, then `ceph crash info <id>` |

Ceph has a [full list of all codes](https://docs.ceph.com/en/latest/rados/operations/health-checks/).

## How full is it?

```bash
ceph df                          # per pool. MAX AVAIL is what you can still write
ceph osd df tree                 # per disk
ceph osd dump | grep ratio       # the limits
```

| Limit | Default | What happens |
|---|---|---|
| nearfull | 85% | Warning |
| backfillfull | 90% | No more data is moved to this OSD |
| full | 95% | **Writing stops** |

**The fullest OSD counts, not the average.** Don't lower the full limit to get an earlier warning: it could stop writing straight away.

## Follow a recovery

```bash
ceph -s
ceph pg dump_stuck
watch -n 10 ceph -s
```

The numbers of `degraded` and `misplaced` objects must go down. If they don't move for an hour, read `ceph health detail` again.

- **degraded:** too few copies. This is the risk
- **misplaced:** enough copies, but not in the right place yet. This is only work

## Slow down or speed up recovery

New versions of Ceph manage this with a [profile](https://docs.ceph.com/en/latest/rados/configuration/mclock-config-ref/):

| Profile | Use it when |
|---|---|
| `balanced` | Default |
| `high_client_ops` | Users notice that it's slow |
| `high_recovery_ops` | You want the copies back quickly, for example at night |

```bash
ceph config get osd osd_mclock_profile
ceph config set osd osd_mclock_profile high_client_ops
ceph config rm osd osd_mclock_profile      # back to the default
```

An older version of this page changed `osd-max-backfills`. With the profiles, [Ceph puts that back](https://docs.ceph.com/en/latest/rados/configuration/mclock-config-ref/) by itself.

## Verify

- The status is `HEALTH_OK`, or every warning has an owner and a ticket
- You saved the output if something was wrong

## See also

- [Common Issues](../../troubleshooting/common-issues/index.md)
- [Procedures](../procedures/index.md)
