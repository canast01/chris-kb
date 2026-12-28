---
tags:
  - operations
description: "How to request, build, review and retire virtual machines without leaving forgotten ones behind."
---
# VM Lifecycle Runbook

<div class="kb-summary">
From the request to the removal of a VM. Every VM needs an owner and an end date or a review date.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: right

q: "Request\nowner, purpose, size"
b: "Build\nfrom a template"
u: "Use\npatch, back up, monitor"
r: "Review\nstill needed?" {shape: diamond}
o: "Switch off,\nthen wait"
d: "Delete"

q -> b -> u -> r
r -> u: yes
r -> o: no
o -> d
```

## Before you begin

- **Naming rule** and **tags** are agreed: owner, application, environment, end date
- **Templates** are patched
- **Access:** permission to create VMs in the right folder, network and datastore

## Step 1: Request

No build without these answers:

- [ ] Owner, and a deputy
- [ ] What it's for, and when it ends or gets reviewed
- [ ] CPU, memory and disk. **Start small,** growing is easy
- [ ] Network, firewall and security level
- [ ] Backup: how often, and how long to keep
- [ ] Who patches the operating system?

## Step 2: Build

1. Deploy from the template: [Scenario: provision a new workload](../../topics/scenarios/provision-new-workload.md).
2. Set the name, tags, folder and storage policy.
3. Install or update VMware Tools.
4. Add backup and monitoring. **Do this now, not later.**

**Verify:** the VM starts, Tools are running, the network and DNS work, the first backup is complete, and the owner can log in.

## Step 3: Review

Every three to six months, or as your rules say:

- [ ] Does the owner still work here, and still need it?
- [ ] Is the size right?
- [ ] Is the operating system still supported?
- [ ] Is there a current backup, and no old snapshot?

This lists VMs that are off:

```powershell
Get-VM | Where-Object PowerState -eq 'PoweredOff' |
  Select-Object Name, Folder, UsedSpaceGB, Notes | Sort-Object UsedSpaceGB -Descending
```

A VM that's off isn't always unused. It can be a replica, a template or a yearly job. **Ask.**

## Step 4: Retire

1. Get **written approval** from the owner.
2. Make a last backup, and **test a restore**. Agree how long to keep it.
3. Shut the VM down, and disconnect its network card.
4. **Wait** for an agreed time, for example 30 days. Somebody may notice.
5. Remove it from backup jobs, monitoring, DNS, Active Directory, firewall and load balancer.
6. Delete it.

| Command | What happens |
|---|---|
| **Remove from Inventory** | The files stay on the datastore. You can register the VM again |
| **Delete from Disk** | The files are **gone for good** |

!!! danger "Before you select Delete from Disk"
    Check the name with a second person. Make sure that no other VM uses its disks, and that the backup can be restored. Raw disks (RDM) on the array need their own clean-up.

## Verify after removal

- [ ] The VM isn't in vCenter, and its folder on the datastore is gone
- [ ] Its address, DNS name and licences are free again
- [ ] The inventory is updated, and the ticket has the approval

## See also

- [Backup coverage](../../reference/inventory/backup-coverage.md)
- [Snapshot Cleanup](snapshot-cleanup.md)
- [Runbooks](index.md)
