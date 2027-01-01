---
tags:
  - dell
  - operations
description: "Dell VPLEX change procedures: readiness checks, consistency groups, Metro link-outage recovery, provisioning and device migration, using commands from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Procedures

<div class="kb-summary">
Change procedures for Dell VPLEX using only commands documented in Dell's GeoSynchrony 6.2 SP2 CLI guide: readiness checks, consistency groups, Metro link-outage recovery with choose-winner and resume-at-loser, provisioning a virtual volume, and device migration.

*Applies to: VPLEX*
</div>

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. Run them at the `VPlexcli:/>` prompt (see [CLI Reference](cli-reference.md)). Check
the guide for your version, and follow Dell's procedures and your change process for anything that touches
production.

!!! danger "In a Metro, the wrong winner loses data"
    During an inter-cluster link outage, the cluster you choose as the **winner** keeps its writes. When the link
    heals, **changes made at the losing cluster during the outage are discarded**. Never choose both clusters as
    winners. If you aren't sure, stop and open a Dell case.

## Change Readiness

- [ ] `health-check` shows no errors
- [ ] `cluster status` shows every cluster's health state as **ok**
- [ ] `validate-system-configuration` reports no errors
- [ ] `rebuild status` shows no active rebuilds you didn't expect
- [ ] For a Metro: `connectivity validate-wan-com` and `ll /cluster-witness` are healthy
- [ ] You know exactly which objects the change touches (`ll` on each context)
- [ ] A rollback plan exists, and `configuration metadata-backup` has been checked recently

## Maintenance Window

- Agree the window and who to call with the application owners
- Freeze other changes on the hosts and the back-end arrays
- Keep the `health-check` output from before the change, so you can compare

## Post-Change Validation

- `health-check` and `cluster status` look the same as before the change, or better
- Hosts still have all their paths (check multipathing on each host)
- `rebuild status` shows only rebuilds you expected

## Consistency Groups

Consistency groups keep a set of volumes together for detach rules and failure handling.

```text
VPlexcli:/> consistency-group summary
VPlexcli:/> ll /clusters/cluster-1/consistency-groups
VPlexcli:/> consistency-group create -n <group> -c cluster-1
VPlexcli:/> consistency-group add-virtual-volumes -v <vol1>,<vol2> -g <group>
VPlexcli:/> consistency-group remove-virtual-volumes -v <vol1> -g <group>
VPlexcli:/> consistency-group set-detach-rule winner -c cluster-1 -d 5 -g <group>
```

`set-detach-rule winner` makes I/O continue only at the chosen cluster if the clusters lose contact; I/O is suspended
elsewhere. If VPLEX Witness is deployed, it overrides the choice when the chosen cluster has failed. With
RecoverPoint, Dell's guide says to wait 2 minutes after changing a detach rule before changing a RecoverPoint
consistency group.

## Metro: Check Distributed Devices and the Link

```text
VPlexcli:/> ds summary
VPlexcli:/> ll /distributed-storage/distributed-devices
VPlexcli:/> connectivity validate-wan-com
VPlexcli:/> ll /cluster-witness
```

## Metro: Inter-Cluster Link Outage

What happens depends on the detach rules and Cluster Witness. If I/O has stopped at both clusters (for example, the
rule is `no-automatic-winner` and the group shows `suspended` with `cluster-departure`), Dell's guide describes this
recovery:

1. **Decide which cluster wins**, with the application owners. The winner's data image is kept.
2. **Make sure the other cluster isn't serving I/O** for the group.
3. **Choose the winner** (it detaches its peer and resumes I/O):

    ```text
    VPlexcli:/> consistency-group choose-winner -c <winning-cluster> -g <group>
    ```

    It asks for confirmation and warns about data divergence. Don't run it at both clusters.

4. **When the link heals**, the losing cluster shows `requires-resume-at-loser` and keeps I/O suspended. **Stop the
   applications at the losing cluster first**, then resynchronize it from the winner and resume I/O:

    ```text
    VPlexcli:/> consistency-group resume-at-loser -c <losing-cluster> -s <group>
    ```

5. Restart the applications at the losing cluster, and watch `rebuild status` until the resync finishes.

## Create a Virtual Volume

How the objects build on each other (from Dell's CLI guide):

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Back-end LUN"
n_a2: "Claimed storage volume"
n_b: "Extent"
n_c: "Local device"
n_d: "Distributed device"
n_e: "Virtual volume"
n_f: "Host sees the volume"
n_a -> n_a2: "storage-volume claim"
n_a2 -> n_b: "extent create"
n_b -> n_c: "local-device create"
n_c -> n_d: "ds dd create (Metro)"
n_c -> n_e: "virtual-volume create"
n_d -> n_e: "virtual-volume create"
n_e -> n_f: "export storage-view addvirtualvolume"
```

Each step changes the configuration. Check names and paths with `ll` before you start.

```text
VPlexcli:/> storage-volume claim -d <storage-volume> -n <name>
VPlexcli:/> extent create -d <storage-volume>
VPlexcli:/> local-device create -n <device> -g raid-0 -e <extent>
VPlexcli:/> virtual-volume create -r <device>
VPlexcli:/> export storage-view addvirtualvolume -v <view> -o <virtual-volume>
```

Then rescan storage on the host and check it has all its paths. For a Metro volume, create a local device at each
cluster and join them with `ds dd create -n <name> -d <device-c1>,<device-c2>` before `virtual-volume create`.

## Migrate a Device to New Storage

```text
VPlexcli:/> dm migration start -n <migration> -f <source-device> -t <target-device>
VPlexcli:/> ll /data-migrations/device-migrations
VPlexcli:/> dm migration commit -m <migration>
VPlexcli:/> dm migration clean -m <migration>
VPlexcli:/> dm migration remove -m <migration>
```

Source and target must both be devices (or both extents). Hosts keep using the same virtual volume. Commit only
when the migration is complete. A larger target's extra space can't be used after the migration. For many
migrations, use `batch-migrate create-plan`, `batch-migrate start` and `batch-migrate commit`.

## Verify

- `health-check` shows no errors and `cluster status` shows **ok**
- `consistency-group summary` shows the groups as expected, with none suspended
- `rebuild status` shows no unexpected rebuilds
- Every host sees its volumes on all paths

---

## See also

- [Vplex — Health Checks](../health-checks/)
- [Vplex — CLI Reference](../cli-reference/)
- [Vplex — Common Issues](../../troubleshooting/common-issues/)
