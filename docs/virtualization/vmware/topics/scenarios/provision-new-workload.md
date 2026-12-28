---
tags:
  - scenarios
  - vmware
description: "Create a production VM properly: right size, storage policy, network, firewall groups, backup and an owner."
---
# Provision a New Workload

<div class="kb-summary">
Agree the size, storage, network, backup and owner before you create the VM. Then check that each one really works.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Get the request:\nowner, size, dates"
b: "Is there room\nin the cluster?" {shape: diamond}
c: "Go to capacity\nplanning"
d: "Choose the storage\npolicy and network"
e: "Create the VM\nfrom a template"
f: "Add NSX tags\nand vCenter tags"
g: "Add backup and\nmonitoring"
h: "Do all checks pass?" {shape: diamond}
i: "Fix it"
j: "Hand over\nto the owner"

a -> b
b -> c: no
b -> d: yes
d -> e
e -> f
f -> g
g -> h
h -> i: no
i -> h
h -> j: yes
```

## Step 1: Get the facts

| Ask | Why |
|---|---|
| Who owns it, and who pays? | Someone must answer when it breaks |
| How much CPU, memory and disk does the app really use? | Too much is wasteful, and can make the VM slower |
| Which systems does it talk to, on which ports? | For the firewall rules |
| How much data can you lose, and how long can it be down? | For backup and disaster recovery |
| When can it be removed? | Test VMs often stay forever |

## Step 2: Choose the size

- **Start small.** Adding CPU or memory later is easy. Taking it away usually needs downtime
- **CPU:** more virtual CPUs than the app uses makes it wait longer for a free slot. Keep the VM inside one physical processor if you can
- **Memory:** what the app needs, plus some room. Only add a **reservation** if the app needs one
- **Disk:** separate disks for the system and the data. Check the free space, also for thin disks

Then check that the cluster can still lose a host. See [Capacity planning](capacity-planning.md).

## Step 3: Choose the storage policy

On vSAN, the policy decides how many failures the data survives. The normal default policy **survives one failure** ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)). An older version of this page said that it had no protection, which was wrong.

The usual choices on the original vSAN design (OSA):

| Policy | Survives | Hosts needed | Space for 100 GB |
|---|---|---|---|
| **RAID-1** | 1 failure | 3 | 200 GB |
| **RAID-5** | 1 failure | 4 | 133 GB |
| **RAID-6** | 2 failures | 6 | 150 GB |
| **No protection** | **0** | 1 | 100 GB. Only for data that you can lose |

The newer design (ESA) works differently. For example, RAID-5 can run on three hosts ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)). **Have one host more than the minimum**, so vSAN can repair itself after a failure.

## Step 4: Create the VM

Use an approved **template** and a customization specification. They give the VM a unique name and identity.

```powershell
$policy = Get-SpbmStoragePolicy -Name "Production-Standard"
$spec   = Get-OSCustomizationSpec -Name "Linux-Prod"

New-VM -Name "app-web-01" `
  -Template (Get-Template "linux-golden") `
  -OSCustomizationSpec $spec `
  -ResourcePool (Get-Cluster "Prod-Cluster") `
  -Datastore (Get-Datastore "vsanDatastore") `
  -Location (Get-Folder "Web" -Type VM) `
  -StoragePolicy $policy
```

`-StoragePolicy` sets the policy while the VM is created ([New-VM reference](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/new-vm)). Before you start the VM, set the CPU and memory, and connect the network adapter to the right port group or NSX segment.

## Step 5: Add the tags

There are **two kinds of tags**, and you may need both:

| Tag | Where | Used by |
|---|---|---|
| **NSX tag** | NSX Manager → **Inventory → Virtual Machines** | Firewall groups |
| **vCenter tag** | vSphere Client, on the VM | Reports, backup jobs, searches |

**A vCenter tag doesn't put a VM in an NSX group** ([KB 446869](https://knowledge.broadcom.com/external/article/446869)). After tagging, open the NSX group and use **View Members** to check that the VM is there.

A VM in no group isn't free of the firewall. **It still gets the rules that apply to everything, and the default rule.** Don't start production use until the owner has tested the connections.

## Step 6: Add backup and monitoring

1. Add the VM to a backup job. **Run one backup now, and restore one file.**
2. Add it to disaster recovery, if the owner needs it.
3. Check that monitoring sees the VM, and that alerts go to the right team.

## Verify

```powershell
$vm = Get-VM "app-web-01"

# Policy on the VM and on every disk. All must say compliant
Get-SpbmEntityConfiguration -VM $vm
Get-HardDisk -VM $vm | Get-SpbmEntityConfiguration

# Size, tools and network
$vm | Select-Object Name, NumCpu, MemoryGB, PowerState,
  @{N='Tools';E={$_.ExtensionData.Guest.ToolsRunningStatus}}
$vm | Get-NetworkAdapter | Select-Object Name, NetworkName, ConnectionState
```

- [ ] VMware Tools is running
- [ ] The policy is compliant for the VM and all disks
- [ ] DNS works, and the time is right
- [ ] The app works, and **traffic that should be blocked is blocked**
- [ ] The first backup worked, and a test file was restored
- [ ] No snapshots are left
- [ ] The owner has accepted it, and the inventory is up to date

## See also

- [VM Lifecycle](../../operations/runbooks/vm-lifecycle.md)
- [NSX microsegmentation](nsx-microsegmentation-rollout.md)
- [VM performance is poor](vm-performance-degraded.md)
- [Scenarios](index.md)
