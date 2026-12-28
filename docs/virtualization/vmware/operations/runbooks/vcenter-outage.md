---
tags:
  - operations
  - vcenter
description: "What to check when vCenter is down, what keeps working, and how to bring it back."
---
# vCenter Outage Runbook

<div class="kb-summary">
vCenter is down. Find out why, bring it back, and know what still works in the meantime.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**Running VMs keep running.** vCenter manages the hosts, it doesn't run the VMs.

| While vCenter is down | |
|---|---|
| Running VMs | Keep running |
| vSphere HA | Still restarts VMs after a host failure, but **without** checking affinity rules ([KB 416349](https://knowledge.broadcom.com/external/article/416349)) |
| vMotion and DRS | Not available. vCenter coordinates both ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)) |
| Distributed switch, static port groups | A VM can't be connected to a port until vCenter is back ([KB 318719](https://knowledge.broadcom.com/external/article/318719)) |
| Managing a single host | Use the host's own page: `https://<host>/ui` |

```d2
direction: down

a: "vSphere Client\ndoesn't open"
b: "Does the management page\nopen? https://vcenter:5480" {shape: diamond}
c: "Is the vCenter VM\nrunning? Check on its host" {shape: diamond}
d: "Power it on.\nRead its console"
e: "Check DNS, network,\nIP address"
f: "Disk full, or a\nservice stopped?" {shape: diamond}
g: "Free space with\nthe Broadcom article"
h: "Check certificates,\nthen start the services"
i: "Still down: support case.\nRestore is the last choice"

a -> b
b -> f: yes
b -> c: no
c -> d: no
c -> e: yes
f -> g: disk
f -> h: service
g -> i
h -> i
```

## Before you begin

- **Access:** the vCenter `root` password, and `root` on the ESXi host that runs the vCenter VM
- **Know where vCenter runs.** Write down the host and datastore of the vCenter VM before you need it
- **Ask what changed:** patches, certificates, DNS, firewall, storage
- **Don't reboot first.** Save the errors, or the cause may be lost

## Step 1: Can you reach it?

```bash
nslookup <vcenter-fqdn>
nslookup <vcenter-ip>
ping -c 3 <vcenter-fqdn>
```

Both lookups must match. Then open `https://<vcenter-fqdn>:5480` and log in as `root`.

If that page doesn't open, log in to `https://<host>/ui` on the host that runs the vCenter VM. Check that the VM is on, and open its console. After a host failure, HA may have moved it, so check the other hosts too.

!!! warning "Never run two copies of vCenter"
    Before you power on a copy, a clone or a restored vCenter, make sure that the old one is off.

## Step 2: Is a disk full?

On the management page, open **Monitor → Disks**. Or connect with SSH as `root` and type `shell`:

```bash
df -h
```

A full disk stops vCenter. `/storage/archive` above 80% is normal. For every other full disk, follow the article for **that** disk in [KB 318953](https://knowledge.broadcom.com/external/article/318953). Don't delete files that the article doesn't name.

## Step 3: Are the services running?

```bash
service-control --status --all
```

Look at the names under `Stopped:`. Some services are stopped on purpose, so compare with your normal list.

Start one stopped service, or all of them:

```bash
service-control --start <service>
service-control --start --all
```

If a service doesn't start, note its name and error, and search for that. All commands are in [KB 344633](https://knowledge.broadcom.com/external/article/344633).

## Step 4: Has a certificate expired?

Expired certificates can stop login and services. Check the dates with the command in [Certificate Rotation](certificate-rotation.md#step-1-check-the-dates).

## Step 5: Get help, or restore

1. Collect a support bundle ([how](evidence-collection.md#vcenter)).
2. Open a Broadcom support case.
3. Restore only when repair isn't possible. You lose the changes made since the backup. See [restore vCenter](vcenter-backup.md#restore).

## Verify

- [ ] You can log in to the vSphere Client with a normal account
- [ ] All hosts are **Connected**
- [ ] HA and DRS are on, with no new alarms
- [ ] The next vCenter backup works
- [ ] Backup, monitoring and automation tools can log in again

## See also

- [vCenter Backup and Restore](vcenter-backup.md)
- [Certificate Rotation](certificate-rotation.md)
- [Scenario: vCenter HA failover](../../topics/scenarios/vcenter-ha-failover.md)
- [vCenter troubleshooting](../../products/vcenter/troubleshooting/index.md)
