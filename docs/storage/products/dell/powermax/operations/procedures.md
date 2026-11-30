---
tags:
  - dell
  - operations
description: "Procedures reference covering Change Readiness, Maintenance Window, Post-Change Validation, Masking Views, Provisioning."
---
# PowerMax — Procedures

<div class="kb-summary">
Procedures reference covering Change Readiness, Maintenance Window, Post-Change Validation, Masking Views, Provisioning.

*Applies to: PowerMax 2500 / 8500*
</div>

!!! danger "Don't use change commands from this page"
    **This page still needs a full safety review.** Other commands here could affect data or
    a host's access to storage. Follow the [PowerMax safety
    steps](#before-any-powermax-change) and Dell's guide for your version.

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Before Any PowerMax Change

These are general safety steps. The snapshot rules come from Dell's **Solutions Enabler 10.0
TimeFinder SnapVX guide**, so check the guide for your version. Nothing here was run on a
real array.

1. Match the **array ID, device IDs, WWNs, storage group, masking view, hosts and owner**. A
   name alone isn't enough. Check whether anything shares them with another host or cluster.
2. Check snapshots, linked targets, restores, clones, SRDF and backups. For anything that
   uses SRDF, follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change)
   too.
3. Check for legal holds. Make sure there's a **tested backup** that the change can't damage.
4. Save the current settings, plan how to recover, and get approval. Have a second person
   check each target.
5. Use Dell's steps for your exact version, **one at a time**. Don't skip prompts or use
   force. **If anything unexpected happens, stop** and contact Dell Support.
6. Check the array, every host path and the app before the next step. **Never write to a disk
   to test it.**

| Action | Risk |
|---|---|
| **Delete or change access** | A masking view, host group or port group may be shared. **One change can stop several live hosts.** Don't delete one because its name is taken or it's in use |
| **Link or relink a snapshot** | Any data that's **only on the target is lost** |
| **Restore a snapshot** | It copies old data back to the **original devices**. A device that wasn't in the snapshot becomes Not Ready. Unmount it from the hosts first, and protect newer data |
| **Terminate a snapshot** | It might be your only recovery copy. Dell says it can't have linked targets or a restore session. **Don't remove those just so you can delete it** |
| **Use a secure snapshot** | Its expiry can be extended, but **not shortened**. You can't delete it early without Dell Support. **It keeps using space** |
| **Delete or wipe a device or drive** | **You may not be able to get the data back** |

---

## Change Readiness

Verify these items before performing any change on the PowerMax — array configuration changes, code upgrades, or DR tests.

- [ ] SRDF state confirmed: `symrdf list -sid XXXX` shows all pairs `Synchronized` or `Consistent` — do not proceed if any pair is in a degraded state without a plan to handle it
- [ ] Protect the data with a tested backup, and a snapshot if it's needed. **Don't rely on a snapshot alone**, and check that the array has enough space
- [ ] Confirm no active SRDF sessions are in the middle of a mode change or link recovery
- [ ] Verify host I/O path health: `powermt display dev=all` on connected hosts shows no dead paths
- [ ] Confirm no outstanding Unisphere alerts that could indicate a pre-existing fault
- [ ] Validate thin pool headroom — confirm the pool has at least 20% free before adding devices or expanding storage groups
- [ ] Confirm Solutions Enabler version matches the running PowerMaxOS version to avoid CLI compatibility issues
- [ ] Inform application owners of the change window and confirm I/O drain or application quiesce plan if needed

| Item | Status | Notes |
|---|---|---|
| SRDF pairs Synchronized / Consistent | | |
| SnapVX pre-change snapshot created | | |
| No active Unisphere alerts | | |
| Host path health verified (powermt / multipath) | | |
| Thin pool headroom ≥ 20% | | |

## Maintenance Window

Steps for planned maintenance on a PowerMax array — applies to firmware upgrades, director replacements, and SRDF maintenance.

1. Notify application owners and confirm the maintenance window; record the start and end time
2. Check that there's a tested backup. If the approved plan needs a snapshot, follow Dell's guide, and check **every device**, the space and when it expires
3. If the change affects SRDF, check **every pair on both arrays** and follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change). **Don't suspend replication unless Dell's steps and your approved plan need it**
4. Quiesce or drain host I/O if the change requires a storage group or masking view modification — coordinate with the application team for a clean I/O halt
5. Perform the change per the approved runbook (firmware upgrade, configuration change, or hardware swap)
6. After the change, run `symcfg -sid XXXX show` to confirm all directors and ports returned to a healthy state
7. If SRDF was suspended, **don't resume it yet**. Check both arrays, which copy has the right data and the copy direction. Protect a consistent R2 copy before any resync. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change)
8. Validate host I/O has resumed and confirm application health with application owners before closing the window

## Post-Change Validation

Run these checks after any change to the PowerMax to confirm the array is healthy and hosts are unaffected.

- [ ] `symcfg -sid XXXX show` — all directors and ports in healthy state, no new faults introduced
- [ ] `symrdf list -sid XXXX` — all SRDF pairs back to `Synchronized` (SRDF/S) or `Consistent` (SRDF/A); resync time noted if SRDF was suspended
- [ ] `sympd list -sid XXXX -failed` — no failed drives; confirm no drive fault was introduced during the change
- [ ] Host multipath validation: `powermt display dev=all` on each affected host shows all paths alive with the expected path count
- [ ] Unisphere Dashboard shows no new alerts introduced by the change
- [ ] CloudIQ shows no new critical findings post-change
- [ ] Application owners confirm I/O has resumed and application is healthy
- [ ] SnapVX pre-change snapshot retained until the post-change validation period has passed (minimum 24 hours)

## Masking Views

A Masking View on PowerMax connects three components — a Storage Group (volumes), a Port Group (FA ports), and an Initiator Group (host HBAs) — to grant a host access to storage. All three must exist before the Masking View can be created.

![Masking Views](../../../../../assets/storage-dell-powermax-operations-procedures-mermaid-svg.svg)

### List and Inspect

![List and Inspect](../../../../../assets/powermax-proc-list-and-inspect.svg)

```bash
# List all masking views
symaccess list -sid <sid> view

# Show a specific masking view
symaccess show view <view_name> -sid <sid>

# Show which masking views a host's initiators are in
symaccess show -inits <wwn> -sid <sid>

# Show all masking views for a storage group
symaccess list -sid <sid> view -sg <sg_name>
```


```text title="Expected output"
Masking View Name                               Storage Group Name
---------------------------------------------------------------------------
prod-app-mv-001                                 prod-app-sg-001
prod-app-mv-002                                 prod-app-sg-002
dev-db-mv-001                                   dev-db-sg-001
uat-web-mv-001                                  uat-web-sg-001
dr-backup-mv-001                                dr-backup-sg-001

Masking View Name:  prod-app-mv-001
Storage Group:      prod-app-sg-001
Port Group:         pg-fc-01
Initiator Group:    ig-app-hosts-01
Host Initiators:    50:00:14:40:12:ab:cd:ef, 50:00:14:40:12:ab:cd:f0

Initiator                       Masking View Name
---------------------------------------------------------------------------
50:00:14:40:12:ab:cd:ef        prod-app-mv-001
50:00:14:40:12:ab:cd:f0        prod-app-mv-001

Masking View Name                               Storage Group Name
---------------------------------------------------------------------------
prod-app-mv-001                                 prod-app-sg-001
prod-app-mv-002                                 prod-app-sg-002
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Symmetrix ID <sid> is invalid` | Verify the correct Symmetrix SID with `symcfg list` and ensure you are connected to the correct array. |
    | `Masking view <view_name> does not exist` | Confirm the masking view name spelling and check available views with `symaccess list -sid <sid> view`. |
    | `No initiators found for WWN <wwn>` | Verify the initiator WWN is correct and registered on the array using `symaccess list -sid <sid> initiator`. |
### Initiator Groups

![Initiator Groups](../../../../../assets/powermax-proc-initiator-groups.svg)

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](#before-any-powermax-change)
    and Dell's guide for your version** instead.

### Port Groups

![Port Groups](../../../../../assets/powermax-proc-port-groups.svg)

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](#before-any-powermax-change)
    and Dell's guide for your version** instead.

### Creating a Masking View

![Creating a Masking View](../../../../../assets/powermax-proc-creating-a-masking-view.svg)

```bash
# Prerequisites: SG, IG, and PG must all exist
# Create the masking view linking all three
symaccess create view -sid <sid> -name <view_name> \
    -sg <sg_name> \
    -ig <ig_name> \
    -pg <pg_name>
```


```text title="Expected output"
Creating Masking View...
Masking View 'PROD_MV_001' created successfully.
Symmetrix ID: 000297900001
Storage Group: SG_PROD_HOSTS
Initiator Group: IG_PROD_ESXi_Cluster
Port Group: PG_FC_4_5_6_7
View Name: PROD_MV_001
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Storage Group '<sg_name>' does not exist` | Verify the storage group exists with `symsg list` and use the correct name. |
    | `Error: Initiator Group '<ig_name>' does not exist` | Confirm the initiator group is created with `symaccess list -type initiator` before creating the masking view. |
    | `Error: Port Group '<pg_name>' does not exist` | Check that the port group exists using `symaccess list -type port` and verify the correct spelling. |
### Deleting a Masking View

![Deleting a Masking View](../../../../../assets/powermax-proc-deleting-a-masking-view.svg)

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](#before-any-powermax-change)
    and Dell's guide for your version** instead.

### Troubleshooting Host Access

![Troubleshooting Host Access](../../../../../assets/powermax-proc-troubleshooting-host-access.svg)

```bash
# Verify host WWN is registered with the array
symcfg -sid <sid> list -dir all | grep <wwn>

# Check which LUNs a host can see
symaccess show view <view_name> -sid <sid> | grep -A 20 "Storage Group"

# Verify host-to-LUN assignment is correct
symdev show <devname> -sid <sid> | grep -A 5 "Host"
```


```text title="Expected output"
# symcfg -sid 000123456789 list -dir all | grep 50:00:09:73:00:1a:2b:3c
Director 4e, Port 0: 50:00:09:73:00:1a:2b:3c (FA-4e:0)
Director 4e, Port 1: 50:00:09:73:00:1a:2b:3c (FA-4e:1)

# symaccess show view prod_view_001 -sid 000123456789 | grep -A 20 "Storage Group"
Storage Group Name: SG_PROD_DB_01
  Symmetrix ID: 000123456789
  Storage Group Type: RDF1+SRDF
  Workload: OLTP
  SLO: Diamond
  Compression: Enabled
  Replication: Enabled
  Host Initiators: 4
  LUN Count: 12
  ...

# symdev show 0ABC -sid 000123456789 | grep -A 5 "Host"
Host Mapping:
  Initiator: 50:00:09:73:00:1a:2b:3c (Port 0e:0)
  Initiator: 50:00:09:73:00:1a:2b:3d (Port 0e:1)
  LUN: 5
  Access: RW
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMCFG ERROR (0): Could not open the Symmetrix device driver` | Verify the Symmetrix CLI is installed and the daemon (symcfg_daemon) is running with `symcfg_daemon -start`. |
    | `Error: View '<view_name>' not found in Symmetrix <sid>` | Confirm the view name is correct and exists on the array using `symaccess list view -sid <sid>`. |
    | `SYMDEV ERROR (0): Device <devname> not found` | Verify the device name (e.g., 0ABC) is valid and exists on the array with `symdev list -sid <sid>`. |
## Provisioning

End-to-end workflow for provisioning storage on Dell PowerMax: create volumes, add to a storage group, and create (or update) a masking view so the host can see the storage.

```d2
direction: right

PREREQ: "PREREQ" {shape: rectangle}
FIX_PRE: "Fix Fabric Zoning\n+ confirm HBA logins" {shape: rectangle}
CHK_SG: "SG already\nexists for host?" {shape: rectangle}
USE_SG: "Use existing SG" {shape: rectangle}
CREATE_SG: "Step 1 — Create SG\nsymsg create hostname_SG\n-srp SRP_1 -slo Diamond" {shape: rectangle}
CREATE_DEV: "Step 2 — Create TDEVs\nsymconfigure: create dev\ncount=N size=XGB sg=hostname_SG" {shape: rectangle}
VERIFY_DEV: "Verify: symsg show hostname_SG" {shape: rectangle}
CREATE_IG: "Step 3 — Create Initiator Group\nsymaccess create hostname_IG\nAdd host HBA WWNs" {shape: rectangle}
CHK_PG: "Port Group\nexists for fabric?" {shape: rectangle}
CREATE_PG: "Step 4 — Create Port Group\nsymaccess create fabric_PG\nAdd FA dir:port pairs" {shape: rectangle}
USE_PG: "Use existing PG" {shape: rectangle}
CREATE_MV: "Step 5 — Create Masking View\nsymaccess create view hostname_MV\n-sg hostname_SG -ig hostname_IG -pg fabric_PG" {shape: rectangle}
HOST_SCAN: "Step 6 — Host Rescan\nrescan-scsi-bus / multipath -ll" {shape: rectangle}
VERIFY: "VERIFY" {shape: rectangle}
TSHOOT: "Troubleshoot:\nsymaccess show view\ncheck zone, WWN, port state" {shape: rectangle}
DONE: "Done — Storage Provisioned" {shape: rectangle}
START: "Start: New Host Needs Storage" {shape: rectangle}

PREREQ -> FIX_PRE
FIX_PRE -> PREREQ
PREREQ -> CHK_SG
CHK_SG -> USE_SG
CHK_SG -> CREATE_SG
CREATE_SG -> USE_SG
USE_SG -> CREATE_DEV
CREATE_DEV -> VERIFY_DEV
VERIFY_DEV -> CREATE_IG
CREATE_IG -> CHK_PG
CHK_PG -> CREATE_PG
CHK_PG -> USE_PG
CREATE_PG -> USE_PG
USE_PG -> CREATE_MV
CREATE_MV -> HOST_SCAN
VERIFY -> TSHOOT
TSHOOT -> VERIFY
VERIFY -> DONE
```

### Prerequisites

![Prerequisites](../../../../../assets/powermax-proc-prerequisites.svg)

Before provisioning, confirm:
- Host HBA WWNs are logged into the fabric and registered with the array
- An appropriate Storage Resource Pool (SRP) and service level exist
- Zoning is in place (if Fibre Channel)

### Step 1 — Create or Identify the Storage Group

![Step 1 — Create or Identify the Storage Group](../../../../../assets/powermax-proc-step-1-create-or-identify-the-storage-group.svg)

```bash
# Check if a suitable SG already exists
symsg list -sid <sid> | grep <hostname>

# Create a new storage group with SRP and service level
symsg create <hostname>_SG -sid <sid> -srp SRP_1 -slo Diamond
```


```text title="Expected output"
Symmetrix ID: 000297123456789
                                    Storage Group Name
------------------------------------------------------------------------
prod-db-01_SG
prod-db-02_SG
web-app-03_SG

(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `symsg: CLI Exception: Could not connect to the Symmetrix array` | Verify the Symmetrix ID (sid) is correct and the management station has network connectivity to the array. |
    | `symsg: CLI Exception: SRP_1 does not exist on array 000297123456789` | Run `symcfg list -srp` to confirm available SRP names and use the correct one in the command. |
### Step 2 — Create Thin Devices

![Step 2 — Create Thin Devices](../../../../../assets/powermax-proc-step-2-create-thin-devices.svg)

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](#before-any-powermax-change)
    and Dell's guide for your version** instead.

### Step 3 — Create the Initiator Group

![Step 3 — Create the Initiator Group](../../../../../assets/powermax-proc-step-3-create-the-initiator-group.svg)

```bash
# Create initiator group for the host
symaccess create -sid <sid> -name <hostname>_IG -type initiator

# Add host HBA WWNs (one per port)
symaccess -sid <sid> -name <hostname>_IG -type initiator add -wwn <wwn_port_a>
symaccess -sid <sid> -name <hostname>_IG -type initiator add -wwn <wwn_port_b>
```


```text title="Expected output"
Creating initiator group <hostname>_IG on array <sid>...
Initiator group <hostname>_IG created successfully.

Adding WWN 50:00:14:40:5a:2b:c1:e3 to initiator group <hostname>_IG...
WWN 50:00:14:40:5a:2b:c1:e3 added successfully.

Adding WWN 50:00:14:40:5a:2b:c1:e4 to initiator group <hostname>_IG...
WWN 50:00:14:40:5a:2b:c1:e4 added successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Initiator group <hostname>_IG already exists on array <sid>` | **Don't delete, remove, link, restore or force anything to clear this error.** It may be in use. Find out what uses it, then follow the [PowerMax safety steps](#before-any-powermax-change). |
    | `Error: Invalid WWN format <wwn_port_a> for array <sid>` | Verify the WWN is 16 hexadecimal characters (e.g., `50:00:14:40:5a:2b:c1:e3`) and matches the HBA port configuration. |
    | `Error: WWN <wwn_port_a> is already assigned to another initiator group` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
### Step 4 — Create or Identify the Port Group

![Step 4 — Create or Identify the Port Group](../../../../../assets/powermax-proc-step-4-create-or-identify-the-port-group.svg)

```bash
# List existing port groups
symaccess list -sid <sid> -type port

# Create a new port group (or reuse an existing one for the fabric)
symaccess create -sid <sid> -name <fabric>_PG -type port
symaccess -sid <sid> -name <fabric>_PG -type port add -dirport 01E:4
symaccess -sid <sid> -name <fabric>_PG -type port add -dirport 02E:4
```


```text title="Expected output"
Symmetrix ID: 000296802151

                                Port Group Name
                                _______________
                                PROD_PG
                                DR_PG
                                TEST_PG

Port Group Name: FABRIC_PG
Symmetrix ID: 000296802151
Type: Port
Last Updated: 01/15/2025 14:32:15

Director:Port
_____________
01E:4
02E:4
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMCLI Exception: Could not open Symmetrix <sid>` | Verify the Symmetrix ID is correct and the array is reachable via `symcfg list -v`. |
    | `SYMCLI Exception: Port Group <fabric>_PG already exists` | Either reuse the existing port group with `symaccess -sid <sid> -name <fabric>_PG -type port add -dirport` or choose a different name. |
    | `SYMCLI Exception: Director port 01E:4 is already assigned to another port group` | Check existing port group assignments with `symaccess list -sid <sid> -type port -detail` and use an unassigned director:port pair. |
### Step 5 — Create the Masking View

![Step 5 — Create the Masking View](../../../../../assets/powermax-proc-step-5-create-the-masking-view.svg)

```bash
# Create masking view linking SG + IG + PG
symaccess create view -sid <sid> -name <hostname>_MV \
    -sg <hostname>_SG \
    -ig <hostname>_IG \
    -pg <fabric>_PG

# Verify masking view
symaccess show view <hostname>_MV -sid <sid>
```


```text title="Expected output"
Creating Masking View <hostname>_MV...
Masking View <hostname>_MV created successfully.

Masking View Name:    <hostname>_MV
Storage Group:        <hostname>_SG
Initiator Group:      <hostname>_IG
Port Group:           <fabric>_PG
Storage Array SID:    000123456789
View State:           Active
Last Modified:        2024-01-15 14:32:18
Symmetrix ID:         000123456789
Num of Initiators:    4
Num of Ports:         8
Num of Devices:       24
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Masking View <hostname>_MV already exists` | **Don't delete, remove, link, restore or force anything to clear this error.** It may be in use. Find out what uses it, then follow the [PowerMax safety steps](#before-any-powermax-change). |
    | `Storage Group <hostname>_SG does not exist` | Verify the storage group name exists with `symaccess show sg -sid <sid>` before creating the masking view. |
    | `Port Group <fabric>_PG not found` | Confirm the port group name is correct and exists using `symaccess show pg -sid <sid>`. |
### Step 6 — Host-Side Validation

![Step 6 — Host-Side Validation](../../../../../assets/powermax-proc-step-6-host-side-validation.svg)

```bash
# On Linux — rescan for new devices
rescan-scsi-bus.sh
echo "- - -" > /sys/class/scsi_host/host*/scan
multipath -ll

# On Windows — rescan via PowerShell
Update-HostStorageCache
Get-Disk | Where-Object OperationalStatus -eq "Offline"
```


```text title="Expected output"
Scanning for SCSI devices...
Scanning host 0...
Scanning host 1...
Scanning host 2...
Scanning host 3...
0 new or changed device(s) found.

mpatha (360000970000192700533533030303030) dm-0 DELL,VMAX450F
size=2.0T features='1 queue_if_no_path' hwhandler='1 alua' wp=rw
`-+- policy='service-time 0' prio=50 status=active
  |- 2:0:0:0 sdb 8:16  active ready running
  |- 3:0:0:0 sdc 8:32  active ready running
  `- 4:0:0:0 sdd 8:48  active ready running

mpathb (360000970000192700533533030303031) dm-1 DELL,VMAX450F
size=5.0T features='1 queue_if_no_path' hwhandler='1 alua' wp=rw
`-+- policy='service-time 0' prio=50 status=active
  |- 2:0:1:0 sde 8:64  active ready running
  |- 3:0:1:0 sdf 8:80  active ready running
  `- 4:0:1:0 sdg 8:96  active ready running
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bash: rescan-scsi-bus.sh: command not found` | Install sg3-utils package with `apt-get install sg3-utils` or `yum install sg3_utils`. |
    | `bash: multipath: command not found` | Install device-mapper-multipath with `apt-get install multipath-tools` or `yum install device-mapper-multipath`. |
    | `Permission denied` | Run the script with `sudo` or as root user. |
### Adding More Devices to an Existing Host

![Adding More Devices to an Existing Host](../../../../../assets/powermax-proc-adding-more-devices-to-an-existing-host.svg)

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](#before-any-powermax-change)
    and Dell's guide for your version** instead.

### Capacity Checks Before Provisioning

![Capacity Checks Before Provisioning](../../../../../assets/powermax-proc-capacity-checks-before-provisioning.svg)

```bash
# SRP free capacity
symcfg -sid <sid> list -srp

# Thin pool subscription
symcfg -sid <sid> show -pool -thin -demand
# Warning: do not exceed 85% subscribed on the SRP
```


```text title="Expected output"
Symmetrix ID: 000297123456789

                                SRP Information
SRP#  SRP_Name      Usable_Cap(GB)  Used_Cap(GB)  Free_Cap(GB)  Free_%
0     SRP_0         524288.0        412160.5      112127.5      21.4
1     SRP_1         524288.0        498245.2      26042.8        5.0
2     SRP_2         524288.0        445632.1      78655.9        15.0

Symmetrix ID: 000297123456789

                    Thin Pool Subscription Information
Pool_Name      Pool_ID  Provisioned(GB)  Subscribed(GB)  Subscription_%
ThinPool_01    1        204800.0         168640.0        82.3
ThinPool_02    2        153600.0         142848.0        93.0
ThinPool_03    3        102400.0         76800.0         75.0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMCFG: Error: Invalid SID <sid>` | Replace `<sid>` with the actual Symmetrix ID (e.g., `000297123456789`). |
    | `SYMCFG: Error: Symmetrix does not respond` | Verify network connectivity to the PowerMax array and confirm the Symmetrix ID is reachable from the management host. |
## Create a Storage Group and Add Devices

A Storage Group (SG) is the logical container that groups volumes under a common service level and host access policy. Create the SG first, then add devices to it.

```bash
# Step 1 — Create the storage group with an SRP and service level
symsg -sid <sid> create <sg-name> -srp SRP_1 -slo Diamond

# Step 2 — Add an existing device to the storage group
symsg -sid <sid> -sg <sg-name> add dev <device-id>

# Step 3 — Verify the storage group contents
symsg -sid <sid> show <sg-name>
```


```text title="Expected output"
Creating storage group SG-PROD-01 on array 000123456789...
Storage group SG-PROD-01 created successfully.

Adding device 0123 to storage group SG-PROD-01...
Device 0123 added to storage group SG-PROD-01.

Storage Group: SG-PROD-01
   SRP: SRP_1
   Service Level: Diamond
   Num Devices: 1
   Device IDs: 0123
   Num Initiators: 0
   Num Masking Views: 0
   Allocated Capacity (GB): 500.0
   Used Capacity (GB): 125.3
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Device 0123 is already in use by another storage group` | Verify the device is not already assigned using `symdev -sid <sid> list` and choose an available device. |
    | `Service Level Diamond not found on SRP SRP_1` | Confirm the SLO name with `symsloprovisioning -sid <sid> list` and use a valid service level like Gold or Silver. |
Verify the output shows the device listed under the storage group with the correct service level applied. If adding multiple devices, repeat the `add dev` command for each device ID or use a device range: `add dev <first-id>:<last-id>`.

## Create a Masking View

A Masking View grants host access by linking a Storage Group (volumes), a Port Group (FA ports), and an Initiator Group (host HBAs). All three components must exist before the Masking View can be created.

```bash
# Create the masking view linking SG, PG, and IG
symaccess -sid <sid> create view \
    -name <view-name> \
    -sg <sg-name> \
    -pg <port-group> \
    -ig <initiator-group>

# Verify the masking view was created
symaccess show view <view-name> -sid <sid>
```


```text title="Expected output"
Symmetrix ID: 000297900001
Masking View Name: PROD_MV_001
Storage Group: PROD_SG_01
Port Group: FA_PG_02
Initiator Group: PROD_IG_LINUX
View Status: Created Successfully

Symmetrix ID: 000297900001
Masking View Name: PROD_MV_001
  Storage Group: PROD_SG_01 (3 LUNs, 500 GB total)
  Port Group: FA_PG_02 (Ports: FA-2E:0, FA-2F:0)
  Initiator Group: PROD_IG_LINUX (4 initiators)
  LUN Mapping: LUN 0-2 mapped
  View Status: Active
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SYMAPI Error: Storage Group '<sg-name>' does not exist` | Verify the storage group name with `symsg list -sid <sid>` and ensure it exists before creating the masking view. |
    | `SYMAPI Error: Initiator Group '<initiator-group>' not found` | Confirm the initiator group exists using `symaccess show ig -sid <sid>` and check the spelling matches exactly. |
    | `SYMAPI Error: Port Group '<port-group>' is already in use by another masking view` | **Don't delete, remove, link, restore or force anything to clear this error.** It may be in use. Find out what uses it, then follow the [PowerMax safety steps](#before-any-powermax-change). |
After creating the masking view, rescan the host to confirm it sees the expected LUNs:

```bash
# Linux
rescan-scsi-bus.sh
multipath -ll

# VMware
esxcli storage core adapter rescan --all
```


```text title="Expected output"
rescan-scsi-bus.sh
Scanning for new SCSI devices...
Scanning host 0 for SCSI target IDs 0-127...
Scanning host 1 for SCSI target IDs 0-127...
Scanning host 2 for SCSI target IDs 0-127...
3 new device(s) found.

multipath -ll
mpatha (360060e8007000900000700009d5a3c11) dm-0 DELL,VRAID
size=500G features='1 queue_if_no_path' hwhandler='1 alua' wp=rw
|-+- policy='service-time 0' prio=50 status=active
| |- 2:0:0:1 sdb 8:16 active ready running
| `- 3:0:0:1 sdc 8:32 active ready running
`-+- policy='service-time 0' prio=10 status=enabled
  |- 4:0:0:1 sdd 8:48 active ready running
  `- 5:0:0:1 sde 8:64 active ready running
mpathb (360060e8007000900000700009d5a3c12) dm-1 DELL,VRAID
size=1T features='1 queue_if_no_path' hwhandler='1 alua' wp=rw
|-+- policy='service-time 0' prio=50 status=active
| |- 2:0:1:1 sdf 8:80 active ready running
| `- 3:0:1:1 sdg 8:96 active ready running

esxcli storage core adapter rescan --all
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `rescan-scsi-bus.sh: command not found` | Install sg3-utils package with `apt-get install sg3-utils` or `yum install sg3-utils`. |
    | `multipath: command not found` | Install device-mapper-multipath with `apt-get install multipath-tools` or `yum install device-mapper-multipath`. |
    | `Error: Unknown command or namespace rescan` | Verify ESXi version supports the command and run `esxcli storage core adapter list` first to confirm adapter names. |
Confirm the host sees the correct number of LUNs and paths before closing the change.

## Create a SnapVX Snapshot

SnapVX provides space-efficient point-in-time snapshots of a storage group. Snapshots can be linked to a target storage group for read/write access without affecting the source.

!!! danger "PowerMax command removed"
    It could delete, overwrite or wipe data, or stop a host from reaching its storage. **Use
    the [PowerMax safety steps](#before-any-powermax-change)
    and Dell's guide for your version** instead.

**Linking a snapshot loses any data that's only on the target.** Prove that the target has no data you need, and check its hosts. Without copy mode, the target doesn't keep the snapshot's data once it's unlinked. Follow the [safety steps](#before-any-powermax-change).

## Perform SRDF Failover and Failback

SRDF failover moves production access from the source (R1) site to the target (R2) site. Use for DR testing or an actual site failure. Always confirm SRDF state before and after each step.

!!! danger "SRDF command removed"
    It could overwrite the newest data, let both sites write, or stop replication. **Use the
    [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version** instead.

For SRDF/A (asynchronous), allow time after failback for the delta to resync before confirming the pair as fully consistent. Monitor resync progress with `symrdf list -sid <sid> -rdfg <group>`.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Powermax — Health Checks](../health-checks/)
- [Powermax — CLI Reference](../cli-reference/)
- [Powermax — Common Issues](../../troubleshooting/common-issues/)
