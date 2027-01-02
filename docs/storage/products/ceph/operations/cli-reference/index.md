---
tags:
  - ceph
  - operations
description: "The most important Ceph commands for daily work: health, disks, pools, PGs, images, S3 and services."
---
# Ceph — CLI Reference

<div class="kb-summary">
The commands that you need most, by topic.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "For" {shape: diamond}
a: "disks\npools"
b: "services"
c: "images"
e: "S3"
a1: "ceph"
b1: "ceph orch"
c1: "rbd"
e1: "radosgw-\nadmin"
q -> a -> a1
q -> b -> b1
q -> c -> c1
q -> e -> e1
```
## Before you begin

- **Access:** a node with the admin key, or `cephadm shell`
- **Healthy first:** run `ceph health detail`. Don't start a change while data is missing or moving
- **Notes:** save what you see before and after

## Health

```bash
ceph -s                    # the most important one
ceph health detail         # what exactly is wrong?
ceph -w                    # follow live
ceph log last 50
ceph crash ls              # did a service crash?
ceph crash info <id>
ceph versions              # do all run the same version?
```

## Space and Speed

```bash
ceph df                    # by pool
ceph osd df tree           # by disk
ceph osd perf              # slow disks
ceph balancer status
```

## Disks (OSD)

```bash
ceph osd tree
ceph osd find <id>                # on which server?
ceph device ls-by-daemon osd.<id> # which disk, with serial number
ceph osd ok-to-stop <id>
ceph osd safe-to-destroy <id>
```

**These change something:** `ceph osd out <id>` moves all data away from the disk. `ceph osd in <id>` brings it back. To replace one, see [Procedures](../procedures/index.md#replace-a-failed-osd).

## Pools

```bash
ceph osd pool ls detail
ceph osd pool get <pool> all
ceph osd pool autoscale-status    # right number of PGs?
ceph osd pool set-quota <pool> max_bytes <bytes>
```

- Normal is `size 3` and `min_size 2`. **Never set `min_size 1`**: you can lose data
- Leave the number of PGs to Ceph: `pg_autoscale_mode on`
- **Deleting a pool deletes all its data.** Ceph's protection is there for a reason

## PGs

```bash
ceph pg stat
ceph pg dump_stuck
ceph pg <pgid> query
ceph pg deep-scrub <pgid>         # check this one now
```

*Inconsistent?* [Look first, then repair](../procedures/index.md#repair-an-inconsistent-pg).

## Images (RBD)

```bash
rbd ls -p <pool>
rbd info <pool>/<image>
rbd status <pool>/<image>         # who uses it?
rbd du <pool>/<image>             # how full is it?
rbd create <pool>/<image> --size 100G
rbd resize <pool>/<image> --size 200G
rbd snap create <pool>/<image>@<name>
rbd snap ls <pool>/<image>
```

After `resize`, also make the file system in the VM larger. **Can't be undone:** `rbd rm`, `rbd snap rm`, `rbd snap rollback`, and making an image smaller.

## S3 (Object Gateway)

```bash
radosgw-admin user list
radosgw-admin bucket list --uid=<user>
radosgw-admin bucket stats --bucket=<name>
radosgw-admin sync status
```

`radosgw-admin user info` **shows the secret key**. `bucket rm --purge-objects` deletes everything in the bucket, for good.

## Servers and Services

```bash
ceph orch host ls
ceph orch ls                      # services
ceph orch ps                      # where does each one run?
ceph orch device ls --wide        # disks
ceph orch daemon restart <name>   # one at a time
ceph orch upgrade status
cephadm logs --name <name>        # on the server itself
```

## Measure the Speed

!!! warning "Only in a test pool"
    This writes as fast as it can, and slows down everybody else.

```bash
rados bench -p <test-pool> 30 write --no-cleanup
rados bench -p <test-pool> 30 rand
rados cleanup -p <test-pool>
```

**Accounts and keys:** some commands show secret keys. Read [Authentication](../../security/authentication/index.md) first.

## Verify

- `ceph -s` shows `HEALTH_OK`, or only warnings that you know
- All placement groups (PGs) are `active+clean`
- `ceph osd tree` shows no OSD that is down

## See also

- [Ceph — Procedures](../procedures/index.md)
- [Ceph's list of all commands](https://docs.ceph.com/en/latest/man/8/ceph/)
