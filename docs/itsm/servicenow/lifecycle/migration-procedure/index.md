---
tags:
  - servicenow
  - lifecycle
description: "System migration step by step: choose the way, plan, first copy, cutover in the safe order, compare data, and keep the source until the owner agrees."
---
# Migration Procedure

<div class="kb-summary">
Move a system without losing data: copy early, stop the application, copy the rest, compare, and keep the old one.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

c: "Copy while\nit's running"
s: "Stop the\napplication"
r: "Copy the rest"
v: "Compare"
n: "Start the new one"
o: "Old one stays off,\nis kept"

c -> s -> r -> v -> n -> o
```

## Which way?

| Way | Interruption | Suits |
|---|---|---|
| Move the running VM (vMotion) | None | Same vCenter or connected ones |
| Replication with switch-over | Minutes | Other data center, large amounts of data |
| Copy files (`rsync`, `robocopy`) | Depends on the last copy | File servers |
| Build new, move only the data | Depends | Old system, a chance to clean up |
| Backup and restore | Hours | Simple, small systems. Also tests your backup |

## Plan

```text
Moves:            <system, from, to>
Owner:            <name>                    Tests:  <name>
Amount of data:   <GB>                      First copy takes: <hours, measured>
Interruption:     <minutes>                 On: <date, from, to, time zone>
Depends on it:    <who knows the old address? firewall, DNS, licenses, certificates, jobs>
Way back until:   <time>, after that new data would be lost
Old one kept:     until <date>, approved by <name>
```

Search for **addresses written into configurations**. They're the most frequent surprise. And two days before, lower the TTL of the DNS entry to 300 seconds.

## Move a running VM

```powershell
# Host and storage in one step. Without -Confirm:$false, so that you're asked
Move-VM -VM <vm> -Destination (Get-VMHost <host>) -Datastore (Get-Datastore <datastore>)
```

First check: enough room, the same network on the new host, and no CD or USB device connected. Don't move several nodes of the same cluster to one host.

## Copy files

```bash
# From the old server. The / at the end of the source is important
rsync -aHAX --numeric-ids --info=progress2 /data/ migration@new01.example.com:/data/
```

Repeat it on several days. Each time it takes less, because only changes are copied. `-A` and `-X` keep access lists and attributes, and need root rights on both sides, for example with `--rsync-path="sudo rsync"`. It's **without** `--delete`: with a wrong path, that would delete other files at the destination.

## Cutover

!!! danger "Cutover steps removed: they could lose or delete data"
    They broke SnapMirror **before** stopping the app, so its latest changes weren't copied. The final `rsync` also used `--delete` on a different folder from the first copy, so it could delete unrelated files. **Don't use saved copies.** Stop the app, make the final copy and check that it succeeded. Have a second person check the exact source and destination. Compare the data before you start the new copy, make sure the old one can't start, and keep the source data until its owner approves removal. This is a general safety rule, not a vendor procedure.

The order:

1. Inform everybody. Stop the application **and its jobs**.
2. Make sure that nobody writes anymore: `sudo lsof +D /data` or `fuser -vm /data`.
3. Last copy. Did it end without errors?
4. **Compare**, with checksums:

    ```bash
    rsync -aHAXn --checksum --itemize-changes /data/ migration@new01.example.com:/data/
    ```

    `-n` only shows. No output means: the same.

5. Files deleted on the old server since the first copy still exist on the new one. Ask the owner whether that matters.
6. Make sure the **old** one can't start by itself: turn off its services and automatic start.
7. Switch the new one on, change DNS or the load balancer.
8. Test technically and by the department.

For NetApp SnapMirror, use [the planned failover steps](../../../../storage/products/netapp/snapmirror/operations/procedures.md#failover-procedure). For anything else, use the vendor's steps for a **planned** switch-over.

## Afterward

- [ ] Monitoring and **backup** for the new system, first backup is good
- [ ] Is anybody still using the old address? Look in the firewall or web server logs
- [ ] CMDB: place, address, relationships
- [ ] Old firewall rules and DNS entries removed, after the waiting time
- [ ] Old system stays off, two to four weeks. Then: [Decommission](../system-decommission/index.md)

!!! danger "Snapshot delete command removed"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.

## Sources

- [rsync](https://download.samba.org/pub/rsync/rsync.1)

## See also

- [Rollback Procedure](../rollback-procedure/index.md)
- [Inventory — Environment Mapping](../../asset-inventory/environment-mapping/index.md)
