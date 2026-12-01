---
tags:
  - ceph
  - operations
description: "Ceph operational procedures: add/replace/decommission OSDs, reweight for capacity balance, scrub management, PG repair, and controlled cluster maintenance..."
---
# Ceph — Procedures

<div class="kb-summary">
Ceph operational procedures: add/replace/decommission OSDs, reweight for capacity balance, scrub management, PG repair, and controlled cluster maintenance with noout/norebalance flags.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

OSD: "OSD" {shape: rectangle}
ADD: "Add new OSD · ceph orch daemon add" {shape: rectangle}
REPL: "Replace failed OSD · safe removal → swap disk → add" {shape: rectangle}
DECOM: "Decommission host · drain all OSDs" {shape: rectangle}
PGM: "PGM" {shape: rectangle}
REPAIR: "Inconsistent PG · find the cause first" {shape: rectangle}
SCRUB: "Scrub scheduling · oscrub / nodeep-scrub flags" {shape: rectangle}
MAINT: "MAINT" {shape: rectangle}
NOOUT: "Set noout flag · prevent auto-out during work" {shape: rectangle}
NORB: "Set norebalance · pause data migration" {shape: rectangle}
CAP: "CAP" {shape: rectangle}
RWU: "reweight-by-utilization · move data off full OSDs" {shape: rectangle}
ADDNODE: "Add new node · ceph orch host add" {shape: rectangle}

OSD -> ADD
OSD -> REPL
OSD -> DECOM
PGM -> REPAIR
PGM -> SCRUB
MAINT -> NOOUT
MAINT -> NORB
CAP -> RWU
CAP -> ADDNODE
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Add a New OSD (Single Device)

!!! danger "Zapping a disk erases it"
    Don't zap a disk to clear an "already in use" error. It could hold data you need. Check
    the host, serial number and current use first, and have someone else check too.

```bash
ceph orch device ls <hostname> --wide
ceph orch daemon add osd <hostname>:/dev/sdX    # only after checking the serial number
ceph osd tree
ceph health detail
```

```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/services/osd/
```

## Replace a Failed OSD

!!! danger "Don't skip the safety checks"
    `ceph osd purge ... --yes-i-really-mean-it` means the same as `--force`. It **skips the
    safety check and can cause permanent data loss**. `ceph orch osd rm --force` also
    skips the waits that protect your data. Don't use either to get past an error. See
    [Removing OSDs](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-osds/) and [cephadm OSDs](https://docs.ceph.com/en/latest/cephadm/services/osd/).

Before you start, check that the other OSDs have enough space for the data that will move. If more than one disk has failed, or any data is unavailable, **stop and get help**. Keep the old disks, and don't erase them.

1. Match the OSD to the right host and disk **by serial number**. Device names like `/dev/sdb` can change.
2. An OSD service spec can **automatically reuse an erased disk**. Set it to `unmanaged: true` first if you don't want that.
3. Schedule the removal. **It starts straight away, without asking you to confirm.** `--replace` keeps the OSD ID for the new disk:

```bash
ceph health detail
ceph orch osd rm <osd-id> --replace
ceph orch osd rm status
```

```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/services/osd/
```

4. Wait for the removal to finish. Ceph moves the data, then checks that the OSD is safe to destroy. If it stays in the queue, **find out why, and don't force it**. To cancel a removal that hasn't finished, use `ceph orch osd rm stop <osd-id>`.
5. Check the serial number again, then replace the disk **in the same host**.
6. Preview your OSD spec with `--dry-run`. If it shows the right disk, apply it.
7. Wait for recovery to finish, then check `ceph health detail` and `ceph osd tree`.

**Encrypted OSDs:** destroying one removes its key, so **its data can never be read again**.

## Decommission a Host (Remove All Its OSDs)

!!! danger "Don't skip the safety checks"
    `ceph osd purge ... --yes-i-really-mean-it` means the same as `--force`. It **skips the
    safety check and can cause permanent data loss**. `ceph orch osd rm --force` also
    skips the waits that protect your data. Don't use either to get past an error. See
    [Removing OSDs](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-osds/) and [cephadm OSDs](https://docs.ceph.com/en/latest/cephadm/services/osd/).

**Draining a host schedules all of its OSDs for removal.** First check that the other hosts have enough space, and that your CRUSH rules and monitors will still work without it. Don't use `--zap-osd-devices` unless you mean to **erase its disks**.

```bash
ceph health detail
ceph orch host drain <hostname>
ceph orch osd rm status
ceph orch ps <hostname>
```

```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/cephadm/host-management/
```

Wait until every OSD has been removed and `ceph orch ps` shows **no daemons** on the host. Then run `ceph orch host rm <hostname>`. If the host is offline and can't be recovered, follow the [offline host steps](https://docs.ceph.com/en/latest/cephadm/host-management/) carefully, because they can cause data loss.

## Reweight OSDs to Balance Capacity

```bash
# Check current utilization per OSD
ceph osd df tree

# Sort to find most-full OSDs
ceph osd df tree | sort -k8 -rn

# Automatic reweight: move data off OSDs more than 115% of average utilization
ceph osd reweight-by-utilization 115

# Manual reweight for a single OSD (lower value = less data placed on it)
ceph osd reweight <id> <0.0–1.0>

# Changing weights moves data. Check free space first, and make small changes.
ceph osd test-reweight-by-utilization 115   # preview only: run this first

# Verify effect after rebalance
ceph osd df tree | sort -k8 -rn
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/control/
```
## Manage Scrub Operations

```bash
# Check scrub status across PGs
ceph pg dump | grep scrub

# Force immediate scrub on a specific PG
ceph pg scrub <pgid>

# Force scrub on all PGs in a pool
ceph osd pool scrub <pool>
ceph osd pool deep-scrub <pool>

# Disable scrub during maintenance window
ceph osd set noscrub
ceph osd set nodeep-scrub

# Re-enable after maintenance
ceph osd unset noscrub
ceph osd unset nodeep-scrub

# Restrict automatic scrub to off-hours
ceph config set osd osd_scrub_begin_hour 1
ceph config set osd osd_scrub_end_hour 5

# Per-pool scrub disable (does not affect other pools)
ceph osd pool set <pool> noscrub 1
ceph osd pool set <pool> nodeep-scrub 1
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/control/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error EINVAL: invalid pool name '<pool>'` | Replace `<pool>` with an actual pool name like `rbd` or `cephfs_data`, or list pools with `ceph osd pool ls`. |
    | `Error ENOENT: pool does not exist` | Verify the pool exists and is not being deleted; check with `ceph osd pool ls`. |
## Repair an Inconsistent PG

!!! danger "Find out what's wrong before you repair it"
    If the copies don't match but none of them has an error, `ceph pg repair` keeps the
    copy on the **primary OSD, which could be the damaged one**.

```bash
ceph health detail
rados list-inconsistent-obj <pgid> --format=json-pretty
```

```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-pg/
```

- **Read errors on one OSD with a failing disk:** you don't need `pg repair`. Replace the OSD, then run a deep scrub of the PG.
- **Copies that don't match, with no errors:** stop and get help to find out which copy is right.
- **Other errors:** read [Repairing an Inconsistent PG](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-pg/) before running `ceph pg repair <pgid>`. Save the results above first, because the list is empty while the repair runs.

Our old steps used `rados get` and then `rados put` on the same object. Don't do that: nothing checks that the copy you read is good, so you could **overwrite the object with bad data**.

## OSD Replacement (Original Procedure — ceph orch)

Don't use our old steps: they forced the removal. Follow [Replace a Failed OSD](#replace-a-failed-osd) instead.

## Add New Node

```bash
# 1. Prepare the new node: install dependencies, configure networking
# 2. Copy SSH key
ssh-copy-id -f -i /etc/ceph/ceph.pub root@new-node

# 3. Add host to cluster
ceph orch host add new-node 10.0.1.30

# 4. Add OSDs from new node
ceph orch daemon add osd new-node:/dev/sdb
ceph orch daemon add osd new-node:/dev/sdc

# 5. Monitor rebalancing (data redistributes to new OSDs)
watch -n 10 ceph -s   # wait for HEALTH_OK

# 6. Adjust CRUSH weight if needed (should happen automatically)
ceph osd tree
```


```text title="Expected output"
/usr/bin/ssh-copy-id: INFO: Source of key(s) to be installed: "/etc/ceph/ceph.pub"
/usr/bin/ssh-copy-id: INFO: attempting to log in with the following key(s):
/usr/bin/ssh-copy-id: INFO: 1 key sent to root@new-node, trying passwd authentication.
Number of key(s) added: 1

Added host 'new-node' with addr '10.0.1.30'

Scheduling osd.4 (device /dev/sdb) on host 'new-node'
Scheduling osd.5 (device /dev/sdc) on host 'new-node'

Every 10.0s: ceph -s                                                    Mon Jan 15 14:32:45 2025

  cluster:
    id:     a1b2c3d4-e5f6-7890-abcd-ef1234567890
    health: HEALTH_WARN
    
  services:
    mon: 3 daemons, quorum ceph-mon01,ceph-mon02,ceph-mon03 (age 2h)
    mgr: ceph-mgr01(active, since 1h), ceph-mgr02(standby, since 1h)
    osd: 6 osds: 6 up, 6 in; 145 GiB data, 892 GiB total, 747 GiB avail
    
  data:
    pools:   3 pools, 96 pg
    objects: 45.2k objects, 142 GiB
    usage:   145 GiB used, 747 GiB / 894 GiB avail
    pgs:     96 active+clean

ID  CLASS  WEIGHT   TYPE NAME          STATUS REWEIGHT PRI-AFF
-1         0.87500  root default
-3         0.87500      host ceph-node01
 0    ssd  0.43750          osd.0        up  1.00000 1.00000
 1    ssd  0.43750          osd.1        up  1.00000 1.00000
-5         0.87500      host new-node
 4    ssd  0.43750          osd.4        up  1.00000 1.00000
 5    ssd  0.43750          osd.5        up  1.00000 1.00000
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh-copy-id: ERROR: failed to open ID file '/etc/ceph/ceph.pub': No such file or directory` | Generate the SSH key pair on the admin node with `ssh-keygen -t rsa -f /etc/ceph/ceph -N ''` before copying. |
    | `Error EINVAL: osd.X: device /dev/sdb does not exist or is not usable` | Verify the device exists on the target node with `ssh root@new-node lsblk` and ensure it is not already partitioned or in use. |
    | `Error: host 'new-node' not found in CRUSH map` | Confirm the host was successfully added with `ceph orch host ls` and check network connectivity to the new node. |
## Maintenance Mode

```bash
# Before maintenance on an OSD node:
ceph osd set noout        # prevent OSDs from being marked out during maintenance

# Perform maintenance (patch, reboot, hardware work)

# Verify OSDs come back up after reboot
ceph osd stat             # all OSDs should be up+in

# Remove noout flag
ceph osd unset noout

# Flags reference:
# noout      = don't mark OSDs out when they disconnect (maintenance safety)
# noin       = don't mark OSDs in when they reconnect
# norecover  = suspend recovery
# nobackfill = suspend backfill
# norebalance= suspend rebalancing
```


```text title="Expected output"
set noout
    osdmap e847: 24 osds: 24 up, 24 in
        flags noout
    pools:   8
    objects: 2.34M
    usage:   847 GiB / 960 GiB avail
    pgs:     672 active+clean

unset noout
    osdmap e851: 24 osds: 24 up, 24 in
        flags 
    pools:   8
    objects: 2.34M
    usage:   849 GiB / 960 GiB avail
    pgs:     672 active+clean
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error EACCES: access denied` | Ensure you have admin-level ceph credentials (typically run with `sudo` or as the `ceph` user with proper keyring permissions). |
    | `Error EINVAL: invalid command` | Verify the cluster is healthy and reachable; check that `ceph.conf` is present and `MON_HOST` is correctly configured. |
    | `Error: no monitors available` | Confirm at least one monitor is running and network connectivity exists to the monitor nodes (check firewall rules and DNS resolution). |
---

## See also

- [Ceph — Health Checks](../health-checks/)
- [Ceph — Common Issues](../../troubleshooting/common-issues/)
- [Ceph — CLI Reference](../cli-reference/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
