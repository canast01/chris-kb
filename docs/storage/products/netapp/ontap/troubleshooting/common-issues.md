---
tags:
  - netapp
  - troubleshooting
search:
  boost: 2
description: "Common Issues reference covering Incident Triage Decision Tree, Quick Reference, Volume Full / Write Errors, Aggregate Capacity Critical, SnapMirror Lag /..."
---
# ONTAP — Common Issues

<div class="kb-summary">
Common Issues reference covering Incident Triage Decision Tree, Quick Reference, Volume Full / Write Errors, Aggregate Capacity Critical, SnapMirror Lag / Unhealthy Relationship and 6 more sections.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>
![ONTAP — Common Issues](../../../../../assets/storage-netapp-ontap-troubleshooting-common-issues.svg)

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
incident_triage_decision_tree: "Incident Triage Decision Tree" {shape: rectangle}
quick_reference: "Quick Reference" {shape: rectangle}
volume_full_write_errors: "Volume Full / Write Errors" {shape: rectangle}
aggregate_capacity_critical: "Aggregate Capacity Critical" {shape: rectangle}
snapmirror_lag_unhealthy_relationshi: "SnapMirror Lag / Unhealthy Relationship" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> incident_triage_decision_tree: investigate
symptom -> quick_reference: investigate
symptom -> volume_full_write_errors: investigate
symptom -> aggregate_capacity_critical: investigate
symptom -> snapmirror_lag_unhealthy_relationshi: investigate
diagnostic_flow -> resolution
incident_triage_decision_tree -> resolution
quick_reference -> resolution
volume_full_write_errors -> resolution
aggregate_capacity_critical -> resolution
snapmirror_lag_unhealthy_relationshi -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## Incident Triage Decision Tree

```d2
direction: right

incident: "Incident Reported" {shape: rectangle}
clusterOk: "cluster show\nAll nodes healthy?" {shape: rectangle}
haCheck: "storage failover show\nHA takeover active?" {shape: rectangle}
waitGiveback: "Wait for auto-giveback\nor run manual giveback" {shape: rectangle}
nodeDown: "Node down — check\ncluster ping-cluster\nhardware / power" {shape: rectangle}
diskOk: "storage disk show -broken\nAny broken disks?" {shape: rectangle}
diskIssue: "Check RAID state\nstorage aggregate show-status\nCheck spares available" {shape: rectangle}
volOk: "volume show -state !online\nAny offline volumes?" {shape: rectangle}
volIssue: "Bring volume online\ncheck aggregate state" {shape: rectangle}
protocol: "Which protocol is failing?" {shape: rectangle}
nfsCheck: "network interface show\nvserver nfs connected-clients show\ncheck export policy" {shape: rectangle}
smbCheck: "vserver cifs show\nvserver cifs domain discovered-servers show\ncheck AD connectivity" {shape: rectangle}
iscsCheck: "vserver iscsi session show\nlun mapping show\nmultipath on host" {shape: rectangle}
smCheck: "snapmirror show -healthy false\ncheck intercluster LIF\ncheck throttle" {shape: rectangle}

incident -> clusterOk
clusterOk -> haCheck
haCheck -> waitGiveback
haCheck -> nodeDown
clusterOk -> diskOk
diskOk -> diskIssue
diskOk -> volOk
volOk -> volIssue
volOk -> protocol
protocol -> nfsCheck
protocol -> smbCheck
protocol -> iscsCheck
protocol -> smCheck
```

## Quick Reference

| Symptom | Likely Cause | Action |
|---|---|---|
| Volume full / write errors to hosts | Volume space exhausted; autogrow not configured or hit max | `volume show -fields used-percent,autosize-mode`; increase max-autosize or delete old snapshots with `volume snapshot delete` |
| Aggregate nearly full (>90%) | Thin-provisioned volumes grew beyond aggregate free space | `storage aggregate show`; move volumes with `volume move start` or reduce snapshot reserves |
| SnapMirror lag exceeding RPO | Network bandwidth contention, dedupe/SnapMirror scheduling conflict, or throttle active | `snapmirror show -fields lag-time,total-transfer-bytes`; adjust schedule; check `snapmirror show -fields current-throttle` |
| NFS mount hangs after SP takeover | Stale NFS lock; automount not recovering after LIF migration | Verify LIF on correct port: `network interface show`; unmount and remount on client; check NFS grace period |
| iSCSI session dropped | LIF failover changed IP; host iSCSI initiator did not reconnect | `vserver iscsi session show`; confirm LIF IP stability; rescan iSCSI on host; verify multipath (`multipath -ll` on Linux) |
| Node takeover not auto-triggering | Storage failover disabled or partner unreachable | `storage failover show`; check cluster interconnect with `cluster ping-cluster -node <node>`; verify `options cf.mode` |
| SMB/CIFS shares inaccessible | CIFS server stopped or Kerberos ticket issue with Active Directory | `vserver cifs show`; `vserver cifs domain discovered-servers show -vserver <svm>`; verify AD connectivity and DNS resolution |
| Slow NFS performance | Jumbo frames not configured end-to-end, or QoS ceiling throttling workload | Check MTU on ONTAP ports (`network port show -fields mtu`) and switches; review QoS stats: `qos statistics performance show` |
| Volume move failing mid-way | Destination aggregate too full, or a cutover window was missed | `volume move show`; check destination aggregate space; re-run `volume move start` with `-cutover-window` extended |
| EMS callhome alerts firing | Disk failure, RAID degraded, or hardware fault | `storage disk show -broken`; `storage aggregate show -state degraded`; check `system health alert show` |

---

## Volume Full / Write Errors

### Symptoms

- Hosts receive write errors or I/O timeouts
- Applications report filesystem full errors
- NFS clients return `No space left on device`
- iSCSI/FC hosts receive SCSI reservation conflicts or status check conditions

### Diagnosis

```bash
# Identify volumes at or near capacity
volume show -fields volume,vserver,used-percent,size,available,autosize-mode

# Check if autogrow is configured and its limits
volume show -vserver <svm> -volume <vol> -fields autosize-mode,max-autosize,grow-threshold-percent

# Check snapshot reserve consumption — snapshots can fill volume space
volume show -vserver <svm> -volume <vol> -fields snapshot-percent,snapshot-count

# List snapshots by size (largest first)
volume snapshot show -vserver <svm> -volume <vol> -fields size,create-time | sort -k2 -rn

# Check aggregate available space — thin volumes must have aggregate backing
storage aggregate show -fields aggr-name,available,percent-used
```

### Resolution

!!! danger "Don't use the old block: it ran five different fixes at once"
    One of them deleted a snapshot. Find out what's using the space first. **Don't delete snapshots just to free space.** One might be someone's only recovery copy, or be needed by a backup, clone or SnapMirror. Check free space in the aggregate, then agree on **one** change with the storage team and data owner. If the volume is almost full, get help straight away. This is a general safety rule, not a NetApp procedure.

These commands only show what's using space:

```bash
volume show -vserver <svm> -volume <vol> -fields size,used,available,percent-used
volume snapshot show -vserver <svm> -volume <vol>
```

```text title="Expected output"
Output varies by system.
```

### Prevention

- Enable autogrow with an explicit maximum on all production volumes
- Set volume snapshot reserve to 10–15% for active volumes; reduce to 5% on volumes with SnapMirror (destination retains snaps separately)
- Monitor volume capacity daily and alert at 80%
- Configure EMS email alerts for `wafl.vol.full` and `wafl.vol.autoSize.fail`

---

## Aggregate Capacity Critical

### Symptoms

- `storage aggregate show` shows aggregate above 90% used
- Volume autogrow fails because aggregate is full
- New volume creation fails with "No space available in aggregate"
- ONTAP issues EMS events: `aggr.nearly.full`, `aggr.full`

### Diagnosis

```bash
# Show all aggregates with usage
storage aggregate show -fields aggr-name,node,available,size,percent-used,state

# Show per-aggregate space breakdown including snapshot reserve
storage aggregate show-space -aggregate <aggr_name>

# Identify which volumes are consuming space
volume show -aggregate <aggr_name> -fields volume,vserver,size,used,percent-used

# Check for volumes with large snapshot reserves
volume show -aggregate <aggr_name> -fields volume,snapshot-percent,percent-used

# Identify volumes with large unused space (candidate for move)
volume show -aggregate <aggr_name> -fields volume,size,used,available | sort -k4
```

### Resolution

!!! danger "Don't use the old block: it ran four different fixes at once"
    Adding disks to an aggregate may be hard or impossible to undo, so don't do it without NetApp's guide and approval. Moving a volume or running storage efficiency adds load, and a smaller snapshot reserve can affect recovery copies. Find out what's using the space, then agree on **one** change with the storage team. If the aggregate is almost full, contact the storage team and NetApp support straight away. **Don't delete data or snapshots just to free space.** This is a general safety rule, not a NetApp procedure.

These commands only show information:

```bash
storage aggregate show -fields size,usedsize,availsize
storage disk show -container-type unassigned
```

```text title="Expected output"
Output varies by system.
```

---

## SnapMirror Lag / Unhealthy Relationship

### Symptoms

- `snapmirror show` reports `healthy: false`
- Lag time exceeds RPO threshold
- Transfer state stuck in `transferring` or `idle` unexpectedly
- EMS events: `snapmirror.dest.lag.warn`, `snapmirror.src.unreachable`

### Diagnosis

```bash
# Show all relationships with health and lag
snapmirror show -fields source-path,destination-path,lag-time,healthy,state,last-transfer-size

# Show only unhealthy relationships
snapmirror show -healthy false

# Check transfer history for failures
snapmirror show-history -destination-path <dest_svm>:<dest_vol>

# Check for throttle limiting transfer speed
snapmirror show -fields current-throttle

# Check intercluster LIF connectivity between clusters
network interface show -role intercluster
cluster peer show

# Verify intercluster LIF reachability
network ping -lif <ic_lif> -vserver <cluster_admin_svm> -destination <remote_ic_lif_ip>
```

Vendor reference for this output: [snapmirror-show-history](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show-history.html), [snapmirror-show](https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html).

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: Intercluster LIF is not configured` | Create an intercluster LIF on both clusters using `network interface create -vserver <admin_svm> -lif <lif_name> -service-policy default-intercluster -home-node <node> -home-port <port> -address <ip> -netmask <mask>`. |

### Resolution

!!! danger "Don't use the old commands: pasting them together could replace the DR copy"
    Find the cause first. Don't run `break`, `resync`, `initialize`, `delete`, `release` or `abort` just to clear an error. Some of these can replace or remove data, or leave you without a working DR copy. Keep the data and snapshots at **both** sites. Work out which copy is correct, then contact the storage team and NetApp support. Use [the SnapMirror steps](../../snapmirror/operations/procedures.md#resync-procedure) for your exact situation. This is a general safety rule, not a vendor procedure.

---

## NFS Mount Hangs / Stale Lock After Failover

### Symptoms

- NFS clients hang indefinitely after a node failover (HA takeover or SP switchover)
- `df` or any file access on the mount hangs
- Linux clients show processes in `D` state (uninterruptible wait)
- Automount does not recover after LIF migration

### Diagnosis

```bash
# Verify the LIF is online and on the correct port
network interface show -vserver <svm> -fields lif,address,curr-node,curr-port,status-oper

# Check if the LIF is on its home port (takeover may have migrated it)
network interface show -vserver <svm> -fields lif,home-node,home-port,curr-node,curr-port

# Check NFS grace period state (clients waiting for lock reclaim)
# (NFSv4 grace period setting, in seconds)
vserver nfs show -vserver <svm> -fields v4-grace-seconds

# Check for connected NFS clients
vserver nfs connected-clients show -vserver <svm>

# Check export policy — did it change during failover?
vserver export-policy show -vserver <svm>
```

Vendor reference for this output: [vserver-nfs-show](https://docs.netapp.com/us-en/ontap-cli/vserver-nfs-show.html), [vserver-nfs-connected-clients-show](https://docs.netapp.com/us-en/ontap-cli/vserver-nfs-connected-clients-show.html).

### Resolution

On the storage side:

```bash
# Revert LIF to home port if it migrated during failover
network interface revert -vserver <svm> -lif <lif_name>

# Verify LIF is accessible from the client IP
network ping -lif <lif_name> -vserver <svm> -destination <client_ip>
```

On the NFS client side:
```bash
# Force unmount a hung NFS mount (lazy unmount)
umount -f -l /mnt/data

# Remount after confirming LIF is accessible
mount -t nfs <lif_ip>:/vol/data /mnt/data

# For automount, bounce the autofs service
systemctl restart autofs
```

If NFSv4 state is stale, the NFS server grace period (default 45 seconds) must expire before new locks are granted. Do not reboot NFS clients during the grace period — this resets their lock reclaim timer.

---

## iSCSI Session Dropped / Host Cannot Access LUN

### Symptoms

- Host multipath shows one or more paths failed
- `iscsiadm -m session` shows disconnected sessions
- Block I/O errors in Linux dmesg: `device-mapper: multipath: Failing path`
- Windows Disk Management shows disk offline

### Diagnosis

```bash
# Check iSCSI sessions from ONTAP side
vserver iscsi session show -vserver <svm>
vserver iscsi session show -vserver <svm> -fields initiator-name,tpgroup

# Check iSCSI LIFs are operational
network interface show -vserver <svm> -data-protocol iscsi

# Verify LUN is online and mapped
lun show -vserver <svm> -fields path,state,mapped
lun mapping show -vserver <svm>

# Check igroup has the correct initiator IQN
lun igroup show -vserver <svm>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: "No iSCSI sessions found for Vserver <svm>"` | Verify the initiator is connected and the target portal group is reachable using `vserver iscsi connection show`. |

### Resolution

```bash
# Bring a LUN back online if it went offline
lun modify -vserver <svm> -path /vol/<vol>/<lun_name> -state online

# Verify iSCSI service is running on the SVM
vserver iscsi show -vserver <svm>
vserver iscsi modify -vserver <svm> -status-admin up
```

Vendor reference for this output: [lun-modify](https://docs.netapp.com/us-en/ontap-cli/lun-modify.html).

On the Linux host:
```bash
# Rescan iSCSI targets
iscsiadm -m session --rescan

# Log back into a target after network recovery
iscsiadm -m node -T <iqn.target> -p <lif_ip>:3260 --login

# Rescan SCSI bus to pick up re-connected LUN
rescan-scsi-bus.sh
multipath -r     # reload multipath maps
```

---

## Storage Failover (HA) Not Triggering

### Symptoms

- A node fails but the partner does not automatically take over
- `storage failover show` shows `Disabled` or `Disconnected`
- Cluster shows one node unreachable but storage is not serving from the surviving node

### Diagnosis

```bash
# Check HA failover state on all nodes
storage failover show

# Expected output: Enabled = true, State = Connected

# Check cluster interconnect (heartbeat link)
cluster ping-cluster -node <node_name>

# Check HA interconnect port state
network port show -node <node_name> -fields port,health-status,link-status

# Check if failover is manually disabled
storage failover show -fields node,enabled,mode
```

### Resolution

```bash
# Re-enable storage failover if it was disabled
storage failover modify -node <node_name> -enabled true

# Trigger a manual takeover (planned maintenance)
storage failover takeover -ofnode <node_to_take_over>

# After node recovery, return ownership
storage failover giveback -ofnode <node_name>

# Force giveback if stuck in partial state
storage failover giveback -ofnode <node_name> -require-partner-waiting false
```

---

## SMB/CIFS Share Inaccessible

### Symptoms

- Windows clients receive "Network path not found" or "Access denied"
- CIFS shares disappear from browsing
- Kerberos errors in Windows event log

### Diagnosis

```bash
# Check CIFS server status and domain join health
vserver cifs show -vserver <svm>
vserver cifs domain discovered-servers show -vserver <svm>

# Check for Active Directory connectivity issues
vserver cifs check -vserver <svm>

# Check CIFS sessions — are any clients connected?
vserver cifs session show -vserver <svm>

# Verify the CIFS LIF is operational
network interface show -vserver <svm> -data-protocol cifs

# Check if the SVM is running
vserver show -vserver <svm> -fields state
```

### Resolution

!!! danger "CIFS repair commands removed: they could lock out Windows users"
    One block deleted and recreated the CIFS server, reset its password and turned off SMB1. If it couldn't rejoin the domain, users could stay locked out. If an SVM is stopped, find out why before you start it: it may be a DR copy that must stay off. Record the current settings, then check DNS, time and the domain account with the Active Directory team. Make **one** approved change at a time, with a way to undo it, or contact NetApp support. This is a general safety rule, not a NetApp procedure.

This command only checks DNS:

```bash
vserver services name-service dns check -vserver <svm>
```

```text title="Expected output"
Output varies by system.
```

---

## Disk Failure / RAID Degraded

### Symptoms

- `storage disk show -broken` lists one or more disks
- EMS event: `raid.config.phy.degraded`, `diskown.diskNotFound`
- `storage aggregate show-status` shows RAID group in `degraded` state

### Diagnosis

```bash
# List all broken disks
storage disk show -broken -fields disk,container-type,bay,shelf,node

# Check RAID status per aggregate
storage aggregate show-status -aggregate <aggr_name>

# Identify available spare disks for automatic RAID rebuild
storage disk show -container-type spare

# Check if reconstruction is already in progress
storage aggregate show -fields aggr-name,state,raid-status

# Get full disk details including location
storage disk show -fields disk,serial-number,bay,shelf,node,rpm,size
```

### Resolution

ONTAP will automatically initiate RAID reconstruction when a spare disk is available. No manual intervention is needed for reconstruction to start.

```bash
# Show RAID layout and disk status for the aggregate
storage aggregate show-status -aggregate <aggr_name>

# Mark a disk as failed if ONTAP has not done so automatically
storage disk fail -disk <disk_id>

# Unfail a disk if it was transiently removed and re-seated successfully
storage disk unfail -disk <disk_id>

# Assign an unassigned spare to replace a failed disk
storage disk assign -disk <spare_disk_id> -owner <node_name>
```

If no spare disks are available, RAID reconstruction cannot proceed. Escalate immediately — a second disk failure in the same RAID group will cause aggregate loss.

---

## Before Calling Support

1. Capture current cluster state: `cluster show`, `storage failover show`, `system health alert show`
2. Collect EMS events for the relevant timeframe: `event log show -time "<start>".."<end>"` (MM/DD/YYYY HH:MM:SS)
3. Generate an AutoSupport: `system node autosupport invoke -node * -type all -message "case <number>"`
4. Note the exact ONTAP version: `system node image show`
5. Record the hardware platform and serial numbers: `system node show -fields model,serialnumber`
6. Describe the timeline of the issue — when it started, what changed (upgrade, config change, load change)
7. Have the NetApp support site login ready: [https://mysupport.netapp.com](https://mysupport.netapp.com)

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Ontap — Diagnostics](../diagnostics/)
- [Ontap — Escalation](../escalation/)
- [Ontap — Health Checks](../../operations/health-checks/)
