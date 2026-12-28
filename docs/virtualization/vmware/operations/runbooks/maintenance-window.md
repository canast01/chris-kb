---
tags:
  - operations
description: "Checklist for planned VMware work: before, during and after the window."
---
# Maintenance Window Runbook

<div class="kb-summary">
A checklist for planned work on hosts, clusters, vCenter, NSX, Aria or VxRail.

*Applies to: vSphere 7.x / 8.x. General good practice*
</div>

```d2
direction: right

b: "Before\nhealth, backup, plan"
g: "Go or no-go?" {shape: diamond}
d: "During\none step at a time"
p: "Going to plan?\nEnough time left?" {shape: diamond}
r: "Roll back"
a: "After\ncheck, tell, close"

b -> g
g -> d: go
d -> p
p -> a: yes
p -> r: no
r -> a
```

## Before you begin

- **Approved change,** with the systems, the time and the owner
- **Steps written down** and tested somewhere else, if possible
- **Rollback plan:** how, how long it takes, and **the latest time to start it**

## Days before

- [ ] Versions work together: [Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability)
- [ ] Release notes and known issues are read
- [ ] The right order is clear. vCenter usually comes **before** the ESXi hosts
- [ ] Files are downloaded, and their checksums are right
- [ ] Users and owners are told
- [ ] Logins, remote consoles and vault access work
- [ ] Vendor support is valid. For risky work, open a case in advance

## One hour before: go or no-go

- [ ] No red alarms, all hosts **Connected**
- [ ] vSAN: healthy, nothing resyncing
- [ ] New, checked [vCenter backup](vcenter-backup.md) and VM backups
- [ ] Current versions and settings are saved
- [ ] No backup or migration jobs run in the window
- [ ] Monitoring is told, so that nobody gets false alarms

**One "no" means: stop and ask the change owner.**

## During

1. Announce the start.
2. Do one step, check it, write down the time.
3. One host at a time: [ESXi Host Maintenance](esxi-host-maintenance.md).
4. Look at the clock. At the latest rollback time, **stop and roll back**, even if you're "almost done".
5. Something unexpected? Stop, take a screenshot, and decide together.

## After

- [ ] All hosts connected, right versions, HA and DRS on
- [ ] VMs run, and owners have tested their apps
- [ ] Storage, network and vSAN have no new alarms
- [ ] Monitoring is on again
- [ ] **Snapshots from the change are removed:** [VM Snapshot](vm-snapshot.md)
- [ ] Backup, monitoring and automation can log in
- [ ] Inventory and ticket are updated, and people are told

## Verify the next day

- [ ] Backups worked
- [ ] No new alarms during the night
- [ ] Performance is as before

## See also

- [Host Evacuation](host-evacuation.md)
- [Scenario: host maintenance and patching](../../topics/scenarios/host-maintenance-patching.md)
- [Version inventory](../../reference/inventory/version-inventory.md)
