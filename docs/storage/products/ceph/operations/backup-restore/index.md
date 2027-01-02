---
tags:
  - ceph
  - operations
description: "Back up and restore Ceph: disk images with daily changes, file snapshots, a copy in a second cluster, and the settings."
---
# Ceph — Backup & Restore

<div class="kb-summary">
Snapshots in the same cluster are no backup. How to get a copy out, and back in.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Snapshot"
b: "Copy to\nanother system"
c: "Test: restore\nto a new image"
a -> b -> c
```
## Before you begin

- **Access:** a node with the admin key, or `cephadm shell`
- **Healthy first:** run `ceph health detail`. Don't start a change while data is missing or moving
- **Notes:** save what you see before and after

| What | How | Is it a backup? |
|---|---|---|
| Disks of VMs (RBD) | export to another system | **yes** |
| Files (CephFS) | snapshot, **and** a copy on another system | only the copy |
| Objects (S3) | copy in a second cluster | no: it also copies what was deleted |
| Settings and keys | the script below | only of the settings |

## Disk Images (RBD)

**The first time, all. Then only the changes.**

```bash
# First time: everything
rbd snap create <pool>/<image>@day1
rbd export-diff <pool>/<image>@day1 /mnt/backup/day1.diff
# Next day: only what changed since day1
rbd snap create <pool>/<image>@day2
rbd export-diff --from-snap day1 <pool>/<image>@day2 /mnt/backup/day2.diff
# Write down the size. You need it to restore
rbd info <pool>/<image>
```

Keep the newest snapshot in Ceph: the next day starts from it. Pause the program first if you can. Otherwise the copy is like after a power cut.

**Restore, always to a new image:**

```bash
rbd create <pool>/<new-image> --size <same-size>
# All files, in the right order
rbd import-diff /mnt/backup/day1.diff <pool>/<new-image>
rbd import-diff /mnt/backup/day2.diff <pool>/<new-image>
```

!!! warning "The old steps didn't work for daily changes"
    They started with `rbd export` and `rbd import`. The new image then has no snapshot, and `import-diff` needs it. Do your scripts work like that? **Test a restore now** ([source](https://docs.ceph.com/en/latest/man/8/rbd/)).

!!! danger "`rbd snap rollback` overwrites the image"
    Everything since the snapshot is gone. Restore to a new image instead.

## Files (CephFS)

```bash
# One snapshot now
mkdir /mnt/cephfs/.snap/before-update
# Get a file back
cp -a /mnt/cephfs/.snap/before-update/<file> /mnt/cephfs/restored/
# Automatic: every day, keep 7
ceph mgr module enable snap_schedule
ceph fs snap-schedule add / 1d
ceph fs snap-schedule retention add / d 7
ceph fs snap-schedule status /
```

Also copy the files from the snapshot to another system, with your backup program.

## A Second Cluster

**Disk images** (RBD mirroring):

| | Journal | Snapshot |
|---|---|---|
| Can be lost | very little | everything since the last snapshot |
| Price | writing takes almost twice as long | little |

```bash
# On the first cluster, after the two clusters know each other
rbd mirror pool enable <pool> image
rbd mirror image enable <pool>/<image> snapshot
rbd mirror snapshot schedule add --pool <pool> 1h
rbd mirror pool status <pool> --verbose
```

**Change over, planned:**

1. Stop everything that uses the image.
2. First cluster: `rbd mirror image demote <pool>/<image>`
3. Second cluster: wait until the status says *remote image demoted*.
4. Second cluster: `rbd mirror image promote <pool>/<image>`

**First cluster gone?** Make sure that nobody can use it. Only then `promote --force`. Afterwards the two differ. `resync` **throws away** the copy where you run it. So be sure which one is right ([source](https://docs.ceph.com/en/latest/rbd/rbd-mirroring/)).

**Objects** (S3): `radosgw-admin sync status` shows if the second zone is up to date. To set it up: [Multisite](https://docs.ceph.com/en/latest/radosgw/multisite/).

## Save the Settings

!!! danger "These files contain keys"
    Encrypt them, and keep them outside the cluster. They **don't contain your data**.

```bash
#!/bin/bash
# ceph-config-export.sh DIR - save a copy of the cluster's settings for reference
# Each run makes a new folder. Exit codes: 0 = OK, 3 = failed. Alert on 3.
umask 077
fail() { echo "FAILED: $1" >&2; exit 3; }
[[ -d "$1" ]] || fail "usage: $0 EXISTING_FOLDER"
DIR=$(mktemp -d "$1/ceph-$(date +%F).XXXXXX") || fail "couldn't create a folder"

save() {
    local file="$DIR/$1"; shift
    "$@" > "$file" || fail "$* (don't use $DIR)"
    [[ -s "$file" ]] || fail "$* gave no output (don't use $DIR)"
}
save config.json      ceph config dump --format json
save config-key.json  ceph config-key dump
save auth.keyring     ceph auth export
save osd.json         ceph osd dump --format json
save specs.yaml       ceph orch ls --export
ceph osd getcrushmap -o "$DIR/crush.bin" || fail "couldn't save the CRUSH map (don't use $DIR)"
[[ -s "$DIR/crush.bin" ]] || fail "the CRUSH map is empty (don't use $DIR)"
echo "Saved: $DIR"
```

Use them to compare. **Never load them all back** into a working cluster: old rules can move a lot of data, and old keys replace the new ones.

## The Cluster Is Broken

- **Keep all disks and the data of all monitors as they are.** Don't make a new cluster on these servers
- **Most monitors are down?** See [what to do first](../../troubleshooting/escalation/index.md). Even with all monitors lost, Ceph can often collect the information from the OSDs again. Do that only [with Ceph's steps](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/), better with support

## Verify

Once every three months, with one real image:

- [ ] Restored to a **new** image, on a test system
- [ ] The file system and the program work with it
- [ ] You know how long it took, and how old the data was

## See also

- [Ceph — Procedures](../procedures/index.md)
- [Ceph — Scripts](../scripts/index.md)
