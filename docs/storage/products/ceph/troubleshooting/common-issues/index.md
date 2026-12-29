---
tags:
  - ceph
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Ceph problems: an OSD is down or full, the cluster is slow, PGs are stuck, clocks differ, or most monitors are down."
---
# Ceph — Common Issues

<div class="kb-summary">
Something is wrong with Ceph. Find your problem here, and see what is safe to do.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

a: "Does ceph -s\nanswer?" {shape: diamond}
b: "Most monitors\nare down"
c: "Is an OSD full?" {shape: diamond}
d: "Stop heavy writers.\nAdd disks"
e: "Is an OSD down?" {shape: diamond}
f: "Check its server,\nlog and disk"
g: "Look up the code in\nceph health detail"

a -> b: no
a -> c: yes
c -> d: yes
c -> e: no
e -> f: yes
e -> g: no
```

## Before you begin

- Save the output of `ceph health detail` before you change anything
- Do these commands not answer? Then most monitors are down. Go to [Monitors are down](#most-monitors-are-down)
- **Stop and get help** if data is unavailable, if more than one disk failed, or if you want to use a word like `force`, `zap` or `lost`

## An OSD is down

Ceph waits about 10 minutes. Then it starts to make new copies on other disks.

```bash
ceph osd tree down
ceph osd find <id>                # on which server is it?
ceph orch ps <server>
```

**Are all OSDs of one server down?** Then the problem is the server, its network or its power, not the disks.

On the server itself:

```bash
cephadm logs --name osd.<id> -- -n 200      # the last 200 lines
dmesg -T | grep -iE "i/o error|out of memory|oom"
lsblk -o NAME,SIZE,MODEL,SERIAL
smartctl -a /dev/<disk>
```

| You see | Do this |
|---|---|
| Disk errors | [Replace the disk](../../operations/procedures/index.md#replace-a-failed-osd). Don't keep restarting the OSD |
| Out of memory | Find out what uses the memory. Add memory, or move other work away |
| No clear reason, and the disk is healthy | Restart it once: `ceph orch daemon restart osd.<id>` |
| It stops again | Save the log and `ceph crash ls`. [Ask for help](../escalation/index.md) |

## An OSD is full

At 95%, Ceph stops writing **to protect your data**.

!!! danger "Don't go around the limit"
    Don't change `min_size`, and don't delete pools, images or snapshots in a hurry. If the disks get really full, OSDs may not start any more.

```bash
ceph health detail
ceph df
ceph osd df tree
```

1. Stop or slow down the apps that write a lot
2. Is one OSD much fuller than the others? Or has an OSD failed? Repair that first
3. **Add disks.** This is [what Ceph recommends](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-osd/)
4. As a **short** emergency step, Ceph allows you to raise the full limit [by a small amount](https://docs.ceph.com/en/latest/rados/operations/health-checks/). Get an expert first. Write down the old value, and put it back later
5. Delete data only if its owner agrees and there is a tested backup

## The cluster is slow

```bash
ceph health detail                     # look for SLOW_OPS and the OSD numbers
ceph osd perf                          # delay per OSD, in milliseconds
ceph -s                                # is it recovering or scrubbing?
```

**Is it always the same OSD?** Then its disk or server is probably bad. On that server, `iostat -x 5 3` shows how busy each disk is. To see what an OSD is waiting for:

```bash
ceph tell osd.<id> dump_ops_in_flight
ceph tell osd.<id> dump_historic_ops
```

**Are many OSDs slow?** Check the network, then the load from clients. If recovery is the cause, choose the profile [`high_client_ops`](../../operations/health-checks/index.md#slow-down-or-speed-up-recovery).

Scrubbing checks your data. If you must pause it, **write down who turns it on again, and when**:

```bash
ceph osd set noscrub
ceph osd set nodeep-scrub
# later:
ceph osd unset noscrub
ceph osd unset nodeep-scrub
```

## PGs aren't active+clean

```bash
ceph health detail
ceph pg dump_stuck
ceph pg <pg id> query
```

| State | Meaning | How bad? |
|---|---|---|
| `active+degraded`, `undersized` | Too few copies, but it works | Wait for the recovery, and find the OSD that is down |
| `peering` for a long time | The OSDs can't agree | **Data can't be reached.** Check the OSDs and the network |
| `inactive`, `down`, `incomplete` | Ceph can't find enough good copies | **Urgent. Get help.** Keep every disk, also the failed ones |
| `stale` | The OSDs of this PG don't report | Are their servers down? |
| `inconsistent` | The copies differ | [Find out why before you repair](../../operations/procedures/index.md#repair-an-inconsistent-pg) |

Don't lower `min_size` to make it work again. You can lose data.

## Clocks differ

Monitors warn when their clocks differ by more than 0.05 seconds.

```bash
ceph time-sync-status
chronyc tracking           # on each monitor server
chronyc sources -v
```

Let all servers use the same time servers. Restart `chronyd` if it doesn't follow them. The warning goes away after a few minutes.

## Most monitors are down

More than half must be up: 2 of 3, or 3 of 5. Without them, the `ceph` command doesn't answer and clients stop.

!!! danger "Keep the data of every monitor"
    **Don't delete or rebuild a monitor.** Copy the data of each monitor first, and get an expert.

1. On each monitor server, check the power, the network, the clock and the free disk space
2. Look at the monitor on its own server:

```bash
cephadm ls | grep -E '"name"|"state"'
cephadm logs --name mon.<name> -- -n 200
```

3. **Bring the old monitors back.** That is nearly always the best repair
4. Does that not work? Follow [Restoring the Monitor Quorum](https://docs.ceph.com/en/latest/cephadm/troubleshooting/) with an expert
5. Is the data of all monitors gone? Stop. See [Troubleshooting Monitors](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/)

## Verify resolution

- `ceph health detail` says `HEALTH_OK`, and nothing is muted
- All OSDs are `up` and `in`, and all PGs are `active+clean`
- Nothing is still turned off: `ceph osd dump | grep flags`
- Users can read and write again

## See also

- [Diagnostics](../diagnostics/index.md): collect more details
- [Known Issues](../known-issues.md): is it a bug in your version?
- [Escalation](../escalation/index.md)
