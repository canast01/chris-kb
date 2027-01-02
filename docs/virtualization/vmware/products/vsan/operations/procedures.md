---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Find the vSAN task you need: maintenance mode, resync, space, disks, hosts, policies, stretched clusters and services."
---
# vSAN — Procedures

<div class="kb-summary">
Pick your task below. The daily ones are on this page, the others on four short pages.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

## Pick Your Task

| I want to… | Go to |
|---|---|
| Restart or service **one host** | [Maintenance mode](#put-a-host-in-maintenance-mode) |
| See or slow down a **resync** | [Resync](#watch-a-resync) |
| Check or free **space** | [Space](#check-the-space) |
| **Switch off** the whole cluster | [Shut down](#shut-down-the-whole-cluster) |
| Replace a **disk**, add or remove a **host** | [Disks and hosts](disks-and-hosts.md) |
| Create, assign or repair a **storage policy** | [Storage policies](storage-policies.md) |
| Work on a **stretched or two-node** cluster, a witness or racks | [Stretched and two-node](stretched-and-two-node.md) |
| **Deduplication, encryption**, or a slow machine | [Cluster services](cluster-services.md) |
| **Upgrade** vSAN or the disk format | [Install & Upgrade](install-upgrade.md) |

## Before you begin

- **Access:** *Read-only* in vCenter is enough to look. Changes need rights on the cluster and its hosts
- **Health first:** Cluster → Monitor → vSAN → **Skyline Health** is green, and nothing is resyncing
- **One thing at a time:** never two hosts, or a host and a disk, at the same moment
- **VxRail or VCF:** use VxRail Manager or SDDC Manager for hosts, disks and upgrades, not these steps

Two commands tell you whether it's safe to start:

```bash
# Look only. Run on one host of the cluster
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

**Go on only if** every object is healthy and there is nothing left to resync. If any object is **inaccessible**, stop and open a support case.

## Put a Host in Maintenance Mode

Before you restart or switch off a host, it must be in maintenance mode.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Is the host coming\nback soon?" {shape: diamond}
b: "Ensure accessibility"
c: "Full data migration"
p: "Run the pre-check"
q: "Any object\ninaccessible?" {shape: diamond}
s: "Stop"
g: "Enter maintenance mode"
a -> b: "yes"
a -> c: "no"
b -> p
c -> p
p -> q
q -> s: "yes"
q -> g: "no"
```

| Choice | Use it for | What happens to the data |
|---|---|---|
| **Ensure accessibility** (default) | Updates, restarts | Stays readable, but with **one copy less** while the host is away. If something else fails now, you can lose data |
| **Full data migration** | Long repairs, or removing the host | All data moves to other hosts. Needs time, space and **at least four hosts** |
| **No data migration** | Whole-cluster shutdown, or when support says so | Nothing moves. Some machines may stop working |

With three hosts, or three fault domains, only *Ensure accessibility* works.

**Steps:**

1. Cluster → **Monitor → vSAN → Data Migration Pre-check**. Select the host and the choice, then **Pre-check**.
2. Read all three tabs: *Object Compliance and Accessibility*, *Cluster Capacity* and *Predicted Health*.
3. Right-click the host → **Maintenance Mode → Enter Maintenance Mode**. Select the same choice.
4. Do your work.
5. Right-click the host → **Maintenance Mode → Exit Maintenance Mode**.
6. **Wait until the resync has finished** before you start on the next host.

With PowerCLI:

```powershell
# $host is reserved in PowerShell, so use another name
$vmHost = Get-VMHost -Name 'esxi-01.example.com' -ErrorAction Stop
Set-VMHost -VMHost $vmHost -State Maintenance -VsanDataMigrationMode EnsureAccessibility
# afterwards
Set-VMHost -VMHost $vmHost -State Connected
```

Source: [Place a member in maintenance mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/working-with-members-of-vsan-cluster-in-maintenance-mode/place-a-member-of-vsan-cluster-in-maintenance-mode.html).

## Watch a Resync

vSAN copies data again after a failure, a policy change or a host's return.

- **vSphere Client:** Cluster → Monitor → vSAN → **Resyncing Objects**
- **On a host:** `esxcli vsan debug resync summary get`

```powershell
Get-VsanResyncingOverview -Cluster (Get-Cluster -Name 'VSAN-LON-01')
```

### When does a repair start?

| What vSAN sees | Repair starts |
|---|---|
| A disk reports that it's **broken** (*degraded*) | **At once** |
| A host or disk is just **gone** (*absent*) | After **60 minutes**, because it may come back |

To start sooner: Skyline Health → *vSAN object health* → **Repair objects immediately**.

**Longer maintenance?** You can raise the 60 minutes: Cluster → Configure → vSAN → Services → **Advanced Options → Object Repair Timer**. Then wait at least **3 minutes** before you go on, and **set it back to 60** afterwards. A lower value doesn't speed up a resync that is already running ([KB 327031](https://knowledge.broadcom.com/external/article/327031), [KB 445909](https://knowledge.broadcom.com/external/article/445909)).

### Slow down a resync

Normally, **don't**. vSAN already gives way to your machines by itself, and Broadcom recommends no manual limit ([KB 326963](https://knowledge.broadcom.com/external/article/326963)). A slower resync also means a longer time with fewer copies.

Only if a resync really makes machines slow:

```bash
# In Mbps, and only for the host you are on
esxcli vsan resync throttle get
esxcli vsan resync throttle set --level 200
# Remove the limit again. Don't forget this
esxcli vsan resync throttle set --level 0
```

## Check the Space

Cluster → Monitor → vSAN → **Capacity**.

```powershell
Get-VsanSpaceUsage -Cluster (Get-Cluster -Name 'VSAN-LON-01') |
    Select-Object CapacityGB, FreeSpaceGB
```

- Keep about **30% free**. Repairs and maintenance need it ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/monitor-the-vsan-cluster/about-vsan-cluster-rebalancing.html))
- At **80%** on any disk, vSAN starts to move data between disks by itself
- Let vSAN watch this for you: Configure → vSAN → Services → **Reservations and Alerts**. Turn on *Operations reserve*, then *Host rebuild reserve*. This doesn't work on stretched or two-node clusters, with fault domains, or with fewer than four hosts

**Free some space.** Old snapshots are the usual cause:

```powershell
Get-VM -Location (Get-Cluster -Name 'VSAN-LON-01') | Get-Snapshot |
    Sort-Object SizeGB -Descending | Select-Object VM, Name, SizeGB, Created -First 20
```

Ask the owner before you delete one. A backup job may still be using it. Then: [vSAN capacity alarm](../../../topics/scenarios/vsan-capacity-alarm.md), or [add disks or a host](disks-and-hosts.md).

## Shut Down the Whole Cluster

For a power cut or a move. Use the wizard. It does the steps in the right order.

1. Skyline Health is green, and nothing is resyncing.
2. Shut down the machines. If vCenter, DNS or Active Directory run **on this cluster**, leave those on for now.
3. Right-click the cluster → **vSAN → Shutdown Cluster**, and follow the wizard.
4. Later: switch on **all** hosts. Then right-click the cluster → **vSAN → Restart Cluster**.
5. Check Skyline Health before you start the machines.

!!! danger "Never just switch off all hosts"
    Don't turn vSAN off in the settings either. If the wizard doesn't work, follow Broadcom's [manual steps](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/shutting-down-and-restarting-the-vsan-cluster/shutting-down-the-vsan-cluster.html) exactly, or ask support.

## Verify

- [ ] Skyline Health is green. Select **Retest**
- [ ] All objects are healthy, and nothing is resyncing
- [ ] No host is still in maintenance mode
- [ ] The repair timer is 60 minutes, and no resync limit is left

## See also

- [Health Checks](health-checks.md)
- [Common Issues](../troubleshooting/common-issues.md)
- [CLI Reference](cli-reference.md)
- [Component states](../architecture/component-states.md)
