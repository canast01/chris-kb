---
tags:
  - operations
  - vcenter
  - vmware
  - vsphere-8
description: "Move virtual machines with vMotion, clean up snapshots, use tags and content libraries, deploy an OVA file and list machines."
---
# vCenter — Virtual Machine Tasks

<div class="kb-summary">
Move machines, clean up snapshots, use tags and templates, and deploy an OVA file.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** rights on the machine, and on the host or datastore it goes to
- **Backup:** is a backup of this machine running now? Then wait
- **PowerCLI:** first [find exactly one object](../../powercli/operations/procedures.md#find-exactly-one-object), then change it

## Move a Machine

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What should move?" {shape: diamond}
h: "vMotion:\nto another host"
s: "Storage vMotion:\nto another datastore"
b: "Both at once"
q -> h: "the machine"
q -> s: "its files"
q -> b: "both"
```

The machine keeps running in all three cases.

1. Right-click the machine → **Migrate**.
2. Choose *compute resource only*, *storage only*, or both.
3. Choose the cluster or host. **Read the field *Compatibility*.** It tells you what doesn't fit.
4. Choose the network, and finish.

```powershell
$vm = Get-VM -Name 'app01' -ErrorAction Stop
Move-VM -VM $vm -Destination (Get-VMHost -Name 'esxi-02.example.com')
Move-VM -VM $vm -Datastore (Get-Datastore -Name 'DS-VMFS-PURE01-02')
```

**To empty a whole host, don't move machines one by one.** Use [maintenance mode](../../esxi/operations/procedures.md#put-a-host-in-maintenance-mode), and DRS finds the right place for each.

| vMotion needs | Why |
|---|---|
| A vMotion adapter on both hosts | At least 250 Mbps for each move |
| Less than 150 ms between the hosts | Long distance needs the right license |
| The same port group names | On standard switches |
| Processors of the same maker, with the same features | Otherwise use [EVC](clusters-and-network.md#mix-old-and-new-processors-evc) |
| No local CD or device attached | The machine is tied to the host |

Shared storage isn't needed if you move both at once. It just takes longer.

Doesn't it work? See [vMotion is failing](../../../topics/scenarios/vmotion-failing.md). Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-and-host-management/migrating-virtual-machines/migration-with-vmotion/host-configuration-for-vmotion/vmotion-networking-requirements.html).

## Clean Up Snapshots

A snapshot isn't a backup. It grows with every change, makes the machine slower, and can fill the datastore. **Delete it within 3 days.**

Find old ones:

```powershell
Get-VM | Get-Snapshot |
    Where-Object { $_.Created -lt (Get-Date).AddDays(-3) } |
    Select-Object VM, Name, Created, @{N='SizeGB'; E={[math]::Round($_.SizeGB, 1)}} |
    Sort-Object Created
```

Then ask the owner, and follow [Remove one snapshot](../../powercli/operations/procedures.md#remove-one-snapshot). Big ones can take hours, so do that outside busy times.

**"Consolidation is needed"?** Snapshot files are left over, although the list is empty:

1. Check that no backup is running on the machine.
2. Machine → tab **Snapshots → Consolidate**.

```powershell
# Which machines need it?
Get-VM | Where-Object { $_.ExtensionData.Runtime.ConsolidationNeeded } | Select-Object Name, VMHost
```

If it fails: [Snapshot consolidation](../../../topics/scenarios/vm-snapshot-consolidation-required.md).

## Tags

A tag is a label, such as owner *Finance* or backup *daily*. Backup tools and storage policies can use them.

1. Menu → **Tags & Custom Attributes → Categories → New**, for example *Backup*. Choose whether a machine can have one or several of them.
2. **Tags → New**, for example *daily*.
3. Right-click a machine → **Tags & Custom Attributes → Assign Tag**.

```powershell
$tag = Get-Tag -Name 'daily' -Category 'Backup' -ErrorAction Stop
# Look first: which machines are in this folder?
$vms = Get-Folder -Name 'Production' | Get-VM
$vms | Select-Object Name
# Then give them the tag
$vms | New-TagAssignment -Tag $tag
# Who has it?
Get-VM -Tag $tag | Select-Object Name
```

**Before you rename or delete a tag,** check which backup jobs use it. Otherwise machines silently drop out of the backup.

## Templates in a Content Library

One place for templates and ISO files, also for several vCenters.

1. Menu → **Content Libraries → Create**.
2. Choose **Local**. To share it with other vCenters, tick *Enable publishing*, and set a password.
3. Choose the datastore.
4. **To add a template:** right-click a machine → **Clone → Clone as Template to Library**.
5. **On the other vCenters:** create a **Subscribed** library with the address of the first one.

| Type | Good to know |
|---|---|
| OVF template | Is copied to other vCenters. The usual choice |
| VM template | Can't be stored in a library on NFS or SMB storage. If you delete it in the library, it's gone in the inventory too |

```powershell
$item = Get-ContentLibraryItem -ContentLibrary 'Templates' -Name 'rhel9'
New-VM -Name 'new01' -ContentLibraryItem $item -ResourcePool (Get-Cluster -Name 'CL-LON-PROD') `
    -Datastore (Get-Datastore -Name 'DS-VMFS-PURE01-01')
```

Update the templates every month.

## Deploy an OVA File

An OVA is a ready-made machine from a vendor.

1. **Is the file genuine?** Compare its checksum with the one on the vendor's page: `shasum -a 256 <file>.ova`.
2. Reserve the IP address and the DNS name.
3. Right-click the cluster → **Deploy OVF Template**, and choose the file.
4. Enter name, folder, cluster, datastore and network. **Read warnings about the certificate of the publisher.**
5. **Customize template:** address, DNS, passwords. Some appliances read these only at the first start, so check them twice.
6. Finish, and take the appliance into your backup **before** you rely on it.

## List Your Machines

```powershell
# Everything, as a file
Get-VM | Select-Object Name, PowerState, NumCpu, MemoryGB, VMHost,
    @{N='Cluster'; E={$_.VMHost.Parent.Name}} |
    Export-Csv -Path .\machines.csv -NoTypeInformation
# Running, but without VMware Tools
Get-VM | Where-Object { $_.PowerState -eq 'PoweredOn' -and
    $_.ExtensionData.Guest.ToolsRunningStatus -ne 'guestToolsRunning' } | Select-Object Name
```

More reports: [Scripts](scripts.md).

## Verify

- [ ] The task shows *Completed*
- [ ] The machine runs, and its network works
- [ ] There's no message about consolidation
- [ ] The next backup of the machine works

## See also

- [PowerCLI — Procedures](../../powercli/operations/procedures.md)
- [Snapshot runbook](../../../operations/runbooks/vm-snapshot.md)
- [vCenter — Procedures](procedures.md)
