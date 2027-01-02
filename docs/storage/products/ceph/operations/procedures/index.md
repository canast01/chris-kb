---
tags:
  - ceph
  - operations
description: "Ceph step by step: add or replace a disk, add or remove a server, repair a PG, balance the space and do maintenance."
---
# Ceph — Procedures

<div class="kb-summary">
Add or replace a disk, add or remove a server, and do maintenance, step by step.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What is\nthe task?" {shape: diamond}
a: "Disk: add\nor replace"
b: "Server: add, remove,\nmaintenance"
c: "PG is\ninconsistent"
q -> a
q -> b
q -> c
```
## Before you begin

- **Access:** a node with the admin key, or `cephadm shell`
- **Healthy first:** run `ceph health detail`. Don't start a change while data is missing or moving
- **Notes:** save what you see before and after

An **OSD** is the Ceph service for one disk. A **PG** is a group of objects that Ceph keeps together.

## Add a Disk

!!! danger "Is the disk really empty?"
    Never erase a disk (*zap*) just because Ceph says that it's in use. Check the server and the **serial number**, and let a second person look too.

```bash
ceph orch device ls <host> --wide
ceph orch daemon add osd <host>:/dev/sdX
ceph osd tree
```

!!! warning "`ceph orch apply osd --all-available-devices` goes on working"
    It takes **every** empty disk on **every** server, also those that you add or erase later. Look first with `--dry-run`. To switch it off, run it again with `--unmanaged=true` ([source](https://docs.ceph.com/en/latest/cephadm/services/osd/)).

## Replace a Failed OSD

!!! danger "Never force it to get past an error"
    `ceph osd purge … --yes-i-really-mean-it` and `ceph orch osd rm --force` skip the checks that protect your data. **The data can then be gone for good.**

**More than one disk failed, or data is missing?** Stop and [get help](../../troubleshooting/escalation/index.md). Keep the old disks.

1. Find the server and the disk **by serial number**. Names like `/dev/sdb` can change.
2. Do the other disks have enough space? Look at `ceph osd df`.
3. Does a rule take empty disks by itself? Set it to `unmanaged: true` if you don't want that.
4. Start. **It doesn't ask again.** `--replace` keeps the number for the new disk. Some versions also erase the old disk.

    ```bash
    ceph orch osd rm <osd-id> --replace
    ceph orch osd rm status
    ```

5. Wait until it's done. Does it hang? Find out why. To stop it: `ceph orch osd rm stop <osd-id>`.
6. Check the serial number again. Change the disk, **in the same server**.
7. Look at your rule with `--dry-run`, then apply it.
8. Wait until the data is back: `ceph -s`.

**Encrypted disk:** its key is deleted too. Nobody can read the old disk any more.

## Add a Server

```bash
ssh-copy-id -f -i /etc/ceph/ceph.pub root@<host>
ceph orch host add <host> <address>
ceph orch device ls <host> --wide
ceph orch daemon add osd <host>:/dev/sdX
ceph -s
```

Ceph then moves data to the new disks. That can take hours, and makes the cluster busier.

## Decommission a Host (Remove All Its OSDs)

!!! danger "Never force it to get past an error"
    `ceph osd purge … --yes-i-really-mean-it` and `ceph orch osd rm --force` skip the checks that protect your data. **The data can then be gone for good.**

First check: do the other servers have enough space? Do the monitors and your rules still work without it?

```bash
ceph orch host drain <host>
ceph orch osd rm status
ceph orch ps <host>
# Only when nothing runs there any more
ceph orch host rm <host>
```

Don't add `--zap-osd-devices` unless the disks may be erased. **Server broken, and never coming back?** That can cost data. Read [Ceph's steps](https://docs.ceph.com/en/latest/cephadm/host-management/#offline-host-removal) first.

## Maintenance Mode

For a restart or a repair. **One server at a time**, and only when all is healthy.

```bash
ceph orch host ok-to-stop <host>
ceph orch host maintenance enter <host>
# … work, restart …
ceph orch host maintenance exit <host>
ceph -s
```

Ceph's services on this server stop, and Ceph doesn't start to copy the data. **Wait for `HEALTH_OK` before the next server.** Does `enter` refuse? Find out why, and don't force it.

## Repair an Inconsistent PG

!!! danger "First look, then repair"
    The copies differ, but none shows an error? Then `ceph pg repair` keeps the copy on the first OSD. **That can be the bad one.**

```bash
ceph health detail
rados list-inconsistent-obj <pgid> --format=json-pretty
```

| You see | Do this |
|---|---|
| Read errors on one failing disk | [Replace the disk](#replace-a-failed-osd). Then `ceph pg deep-scrub <pgid>` |
| Copies differ, without an error | Stop, and get help |
| Something else | Read [Ceph's page](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-pg/), before `ceph pg repair <pgid>` |

Never write an object back that you read from Ceph (`rados get`, then `rados put`). You could save the bad copy over the good ones.

## Some Disks Are Fuller Than Others

Ceph's **balancer** does this by itself, and it's on by default.

```bash
ceph balancer status
ceph osd df tree
```

- **It's off?** `ceph balancer on`. This moves data
- **It's on, and still uneven?** Then often a server or a disk is smaller, or a pool has too few PGs: `ceph osd pool autoscale-status`
- Don't use `reweight-by-utilization` while the balancer is on. The two work against each other

## Pause the Checks (Scrub)

Ceph reads all data regularly, to find damage. Only pause it for a short time.

```bash
ceph osd set noscrub
ceph osd set nodeep-scrub
# Afterwards. Don't forget it!
ceph osd unset noscrub
ceph osd unset nodeep-scrub
```

Better: only at night, such as from 1 to 5.

```bash
ceph config set osd osd_scrub_begin_hour 1
ceph config set osd osd_scrub_end_hour 5
```

Is the time too short? Then `ceph health detail` shows PGs that were *not deep-scrubbed in time*.

## Verify

- `ceph -s` shows `HEALTH_OK`, or only warnings that you know
- All placement groups (PGs) are `active+clean`
- `ceph osd tree` shows no OSD that is down

## See also

- [Ceph — Health Checks](../health-checks/index.md)
- [Ceph — Common Issues](../../troubleshooting/common-issues/index.md)
- [Ceph — CLI Reference](../cli-reference/index.md)
