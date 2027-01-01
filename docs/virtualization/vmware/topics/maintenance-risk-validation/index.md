---
tags:
  - vmware
description: "Checks before a host goes into maintenance mode in vSphere and vSAN: what stops you, which vSAN option to choose, and how to do it safely."
---
# Maintenance Risk Validation

<div class="kb-summary">
May this host go into maintenance mode now?

*Applies to: vSphere and vSAN 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "All hosts and vSAN\nhealthy?"
b: "Room for one\nhost less?"
c: "vSAN pre-check\nis green?"
d: "Start"
x: "Stop.\nRepair first"
a -> b: "yes"
b -> c: "yes"
c -> d: "yes"
a -> x: "no"
b -> x: "no"
c -> x: "no"
```

## Stop if one of these is true

| Check | Stop if |
|---|---|
| Hosts | Another host is away or in maintenance mode |
| vSAN health | Something is red |
| vSAN copying | Not finished |
| Room | The other hosts can't carry the VMs |
| Hardware | Another host shows a disk, power or memory error |
| Backup | The last one failed, or one is running now |
| Alarms | One is open that nobody can explain |

Most of it is in one script: [Check a cluster](../cluster-state-validation/index.md).

## With vSAN: pre-check

**Cluster > Monitor > vSAN > Data Migration Pre-check**. Choose the host and the option, then **Pre-check**. It moves nothing, and shows which data would be at risk.

| Option | Meaning | Good for |
|---|---|---|
| **Ensure accessibility** (default) | All data stays reachable, but some of it has one copy less | Short work, such as an update |
| Full data migration | Everything is copied away first. Takes long | Long work, or the host doesn't come back |
| No data migration | Copies nothing. **Data can become unreachable** | Don't use it for normal work |

With *Ensure accessibility*, a second failure in this time can cost data. So have a backup. If the work takes more than **60 minutes**, vSAN starts to build the missing copies.

## Do it

```powershell
$h = Get-VMHost '<host>'

# without vSAN
Set-VMHost $h -State Maintenance

# with vSAN
Set-VMHost $h -State Maintenance -VsanDataMigrationMode EnsureAccessibility
```

If it doesn't get ahead, look which VMs are still there: `Get-VM -Location $h | Where-Object PowerState -eq 'PoweredOn'`. Common reasons: a connected CD, a rule that binds the VM to the host, or DRS isn't fully automated.

## Afterwards

1. `Set-VMHost $h -State Connected`
2. Wait until vSAN has finished copying: `esxcli vsan debug resync summary get`
3. Run the [check](../cluster-state-validation/index.md) again and compare
4. Only then the **next** host

Sources: [pre-check](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/working-with-members-of-vsan-cluster-in-maintenance-mode/check-the-data-migration-capabilities-of-a-host-in-the-vsan-cluster.html), [maintenance mode with vSAN](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/expanding-and-managing-a-vsan-cluster/working-with-members-of-vsan-cluster-in-maintenance-mode.html), [take a host out for a time](https://knowledge.broadcom.com/external/article/377708)

## See also

- [HA admission control](../ha-admission-control/index.md)
- [DRS and vMotion](../drs-vmotion-behavior/index.md)
