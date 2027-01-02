---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "Find the ESXi task you need: maintenance mode, restart, a host that does not respond, removing a host, network, storage and settings."
---
# ESXi — Procedures

<div class="kb-summary">
Pick your task below. Work on the host itself is on this page. Network, storage and settings each have a short page.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

## Pick Your Task

| I want to… | Go to |
|---|---|
| Empty or **restart** a host | [Maintenance mode](#put-a-host-in-maintenance-mode) |
| Fix a host that's **not responding** | [Not responding](#the-host-is-not-responding) |
| **Remove** a host for good | [Remove a host](#remove-a-host) |
| Add a **VMkernel adapter**, VLAN, MTU, DNS or firewall rule | [Network](network.md) |
| **Rescan**, mount or remove a datastore, set up iSCSI | [Storage](storage.md) |
| Set **time, logs, SNMP**, root password or lockdown mode | [Host settings](host-settings.md) |
| **Add** a new host | [Add a host to a cluster](../../../topics/scenarios/add-esxi-host-to-cluster.md) |
| **Update** ESXi | [Install & Upgrade](install-upgrade.md) |

## Before you begin

- **Access:** *Administrator* on the host in vCenter. For `esxcli`, SSH to the host
- **One host at a time**
- **Room:** the other hosts can carry its machines. Check HA admission control
- **vSAN:** everything is healthy, and nothing is resyncing
- **VxRail or VCF:** use VxRail Manager or SDDC Manager to add, remove and update hosts

Is the host healthy now?

```bash
# Look only
esxcli storage core path list | grep "State: dead"   # no output is good
esxcli network nic list                              # the cards you use are Up
esxcli system ntp test
```

## Put a Host in Maintenance Mode

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Right-click the host,\nEnter Maintenance Mode"
b: "DRS moves the\nrunning machines"
c: "Host is empty"
w: "Do your work"
e: "Exit Maintenance Mode"
k: "Check, then\nthe next host"
a -> b -> c -> w -> e -> k
```

1. Right-click the host → **Maintenance Mode → Enter Maintenance Mode**.
2. Select **Move powered-off and suspended virtual machines**, if you want those to move too.
3. **vSAN?** Choose what happens to the data. See [vSAN maintenance mode](../../vsan/operations/procedures.md#put-a-host-in-maintenance-mode).
4. Wait for the task. **Is it stuck?** A machine can't move. See [what stops it](install-upgrade.md#update-a-cluster).
5. Do your work.
6. **Maintenance Mode → Exit Maintenance Mode**, then do the [checks](#verify).

Without fully automated DRS, you have to move the machines yourself.

```powershell
# $host is reserved in PowerShell, so use another name
$vmHost = Get-VMHost -Name 'esxi-01.example.com' -ErrorAction Stop
Set-VMHost -VMHost $vmHost -State Maintenance
Get-VM -Location $vmHost        # nothing left that is powered on?
# afterwards
Set-VMHost -VMHost $vmHost -State Connected
```

**On a vSAN host**, add `-VsanDataMigrationMode EnsureAccessibility`.

### Restart it

Right-click the host → **Power → Reboot**, and enter a reason. Or on the host itself:

```bash
# Works only in maintenance mode
esxcli system shutdown reboot --reason "Firmware update"
```

## The Host Is Not Responding

The host sends a sign of life to vCenter every 10 seconds, on UDP port 902. After 60 seconds without one, vCenter shows *Not responding*. **The virtual machines often still run**, so don't just switch the host off.

1. Can you ping the host? If not, check the network and the console (iDRAC, iLO).
2. Does the host's own page open, `https://<host>/ui`?
3. **It drops out again every 60 seconds?** Then a firewall blocks UDP 902 from the host to vCenter ([KB 318647](https://knowledge.broadcom.com/external/article/318647)).
4. Right-click the host → **Connection → Connect**.
5. Still gone? Restart the two management agents. Machines keep running:

```bash
/etc/init.d/hostd restart
/etc/init.d/vpxa restart
```

Wait 2 minutes. It's normal that the host shows *Not responding* while this runs.

!!! danger "Don't use services.sh restart"
    Nor *Restart Management Agents* in the console menu, if the host uses **vSAN, NSX, LACP or shared graphics cards**. Restart only the two agents above ([KB 320280](https://knowledge.broadcom.com/external/article/320280)).

More: [Host disconnected, step by step](../../../topics/scenarios/esxi-host-disconnected.md).

## Remove a Host

1. **vSAN?** Follow [Remove a host](../../vsan/operations/disks-and-hosts.md) there first. Otherwise you can lose data.
2. Put the host in [maintenance mode](#put-a-host-in-maintenance-mode), **while it's still connected**.
3. Check that **no machines are left**, also none that are powered off. They would disappear from vCenter together with the host.
4. **NSX?** Remove NSX from the host, in NSX Manager.
5. **Distributed switch?** Go to *Networking*, right-click the switch → **Add and Manage Hosts → Remove hosts**.
6. Check that all NFS datastores respond. Otherwise the next step fails.
7. Have a second person check the host name. Then right-click the host → **Remove from Inventory**.
8. Clean up: DNS, IP addresses, SAN zones, the host entry on the arrays, backup and monitoring.

Don't disconnect the host first, if you can avoid it. From a disconnected host, vCenter can't remove its agent. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-and-host-management/managing-hosts-in-the-vsphere-client/remove-a-host-from-vcenter-server.html).

### Erase the disks

Only for a host that leaves the company or gets a new job:

- **Before the disk goes out of your hands,** use the secure erase function of the server maker, as your security team says. Deleting partitions doesn't erase the data
- **To use a disk again inside your company:** host → Configure → **Storage Devices** → select the disk → **Erase Partitions**. Check the disk twice: **local, and not in use**
- **Take away shared LUNs first.** Otherwise you could erase a datastore that other hosts still use

## Verify

- [ ] The host is **Connected**, without new alarms
- [ ] No dead paths, and all network cards are up
- [ ] `esxcli system ntp test` is fine
- [ ] HA is running on the host: *Summary* tab
- [ ] A test machine can move to the host and back
- [ ] vSAN is healthy, and the resync has finished

## See also

- [ESXi — Health Checks](health-checks.md)
- [ESXi — Common Issues](../troubleshooting/common-issues.md)
- [Host maintenance runbook](../../../operations/runbooks/esxi-host-maintenance.md)
