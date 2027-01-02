---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Choose, create and assign a vSAN storage policy, and repair machines that are not compliant."
---
# vSAN — Storage Policies

<div class="kb-summary">
Choose, create and assign a storage policy, and repair machines that are not compliant.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

A storage policy says **how many failures** a machine's data must survive, and how. vSAN then places the copies.

## Before you begin

- **Access:** the privileges *Profile-driven storage view* and *update*
- **Health first:** all objects are healthy, and nothing is resyncing
- **Space:** a change to another RAID type writes the data again, and needs free space for that time

## Which Policy Needs How Many Hosts?

| Survives | How | OSA hosts | ESA hosts | 100 GB needs |
|---|---|---|---|---|
| 1 failure | RAID-1 | 3 | 3 | 200 GB |
| 1 failure | RAID-5 | 4 | 3 | OSA 133 GB · ESA 150 GB, or 125 GB with six or more hosts |
| 2 failures | RAID-1 | 5 | 5 | 300 GB |
| 2 failures | RAID-6 | 6 | 6 | 150 GB |

- **One host more than the minimum** lets vSAN repair itself after a failure
- RAID-5 and RAID-6 need **all-flash**
- **ESA:** use RAID-5 or RAID-6. They save space, and with ESA they're fast
- **OSA:** RAID-1 can be faster for machines that write a lot
- With fault domains, count the **racks**, not the hosts

Source: [RAID-5 and RAID-6 in vSAN](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/increasing-space-efficiency-in-a-vsan-cluster/using-raid-5-6-erasure-coding-in-vsan-cluster.html).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Six hosts\nor more?" {shape: diamond}
b: "ESA, or four\nOSA hosts?" {shape: diamond}
r6: "RAID-6\nsurvives 2"
r5: "RAID-5\nsurvives 1"
r1: "RAID-1\nsurvives 1"
a -> r6: "yes"
a -> b: "no"
b -> r5: "yes"
b -> r1: "no"
```

*For all-flash clusters, when saving space matters most.*

**ESA only:** let vSAN choose. Cluster → Configure → vSAN → Services → Storage → Edit → **Auto-Policy Management**.

## Create a Policy

1. Menu → Policies and Profiles → **VM Storage Policies → Create**.
2. Give it a name that says what it does, such as `vSAN-RAID5-1-failure`.
3. Select **Enable rules for "vSAN" storage**.
4. *Availability* tab: **Failures to tolerate**. For stretched clusters also **Site disaster tolerance**.
5. *Storage rules* and *Advanced policy rules*: leave the defaults, unless you have a reason. An **IOPS limit** for one loud machine is here too.
6. Check that your vSAN datastore is under **Compatible**. Then **Finish**.

Make your own policies. Don't change the default one: it counts for every machine without a policy, in **all** clusters of this vCenter.

With PowerCLI:

```powershell
$rules = @(
    New-SpbmRule -Capability (Get-SpbmCapability -Name 'VSAN.hostFailuresToTolerate') -Value 2
    New-SpbmRule -Capability (Get-SpbmCapability -Name 'VSAN.replicaPreference') -Value 'RAID-5/6 (Erasure Coding) - Capacity'
)
New-SpbmStoragePolicy -Name 'vSAN-RAID6-2-failures' -AnyOfRuleSets (New-SpbmRuleSet -AllOfRules $rules)
```

With *RAID-5/6*, the number of failures decides: **1 gives RAID-5, 2 gives RAID-6**.

## Assign It to a Machine

**vSphere Client:** right-click the machine → VM Policies → **Edit VM Storage Policies** → select the policy.

**PowerCLI.** A machine has two parts, and both need the policy:

```powershell
$vm     = Get-VM -Name 'my-vm' -ErrorAction Stop
$policy = Get-SpbmStoragePolicy -Name 'vSAN-RAID6-2-failures' -ErrorAction Stop

# 1. The machine's own files
Set-SpbmEntityConfiguration -Configuration (Get-SpbmEntityConfiguration -VM $vm) -StoragePolicy $policy
# 2. All its disks
Set-SpbmEntityConfiguration -Configuration (Get-SpbmEntityConfiguration -HardDisk (Get-HardDisk -VM $vm)) -StoragePolicy $policy
```

!!! warning "Not all machines at once"
    Each change can start a resync. Do a few machines, wait until the resync has finished, then the next few.

## Find Machines That Are Not Compliant

**vSphere Client:** Cluster → Monitor → vSAN → **Virtual Objects**.

```powershell
Get-SpbmEntityConfiguration -VM (Get-VM -Location (Get-Cluster -Name 'VSAN-LON-01')) |
    Where-Object ComplianceStatus -ne 'compliant' |
    Select-Object Entity, StoragePolicy, ComplianceStatus
```

Nothing in the list is good, if the command gave **no error**.

## Remediate Non-Compliant Objects

Find the cause first. Applying the policy again doesn't help if the cluster can't fulfil it.

| What you see | Cause | Do this |
|---|---|---|
| A resync is running | vSAN is already repairing | Wait |
| A host or disk is missing | Too few places for the copies | Bring it back, or [replace it](disks-and-hosts.md) |
| All hosts are fine, little space | No room for a new copy | [Free space](procedures.md#check-the-space) |
| The policy needs more hosts than you have | Wrong policy | Assign one that fits |
| *Out of date* | The policy was changed, but not applied | Reapply it, see below |

**Reapply:** VM Storage Policies → select the policy → **Reapply VM Storage Policy**. Do this in quiet hours, because it can start a resync for **every** machine with this policy.

Our [script](scripts.md#repair-a-storage-policy) repairs them one by one.

## Verify

- [ ] The machine and **all** its disks show *Compliant*
- [ ] Nothing is resyncing
- [ ] There is still enough free space

## See also

- [Which vSAN policy?](../../../../../reference/decision-trees/vsan-policy.md)
- [Procedures](procedures.md)
- [How vSAN works](../architecture/how-it-works.md)
- [Broadcom: define a storage policy](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/using-vsan-policies/define-a-storage-policy-for-virtual-san.html)
