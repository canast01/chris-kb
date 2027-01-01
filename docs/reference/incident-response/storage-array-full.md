---
tags:
  - storage
  - vmware
  - incident-response
description: "First actions when a datastore, volume or storage array is full: find which layer is full, make space safely, and start the stopped VMs again."
---
# INC-002: Storage Array / Datastore Full

<div class="kb-summary">
A datastore, a volume or the whole array is full. VMs stop, or can no longer write. Make space first, and only then clean up.

*Applies to: vSphere 8 and 9 · VMFS, NFS and vSAN · NetApp ONTAP 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Which layer is full?" {shape: diamond}
b: "Datastore"
c: "Volume or array"
d: "vSAN"
e: "Add space, or\nmove a VM away"
f: "Add space on\nthe array"
g: "Its own rules"
h: "Answer the stopped\nVMs with Retry"
a -> b -> e -> h
a -> c -> f -> h
a -> d -> g
```

| Situation | Priority |
|---|---|
| VMs have stopped, or can't write | **P1** |
| Less than 10% free | **P2**, and act today |

## First Ten Minutes

1. **Stop what grows.** Pause new VMs, copies and large jobs. Ask the backup team before you stop a backup.
2. **Look at both layers.** With thin storage, the array can be full while the datastore still shows free space ([KB 409314](https://knowledge.broadcom.com/external/article/409314)).

    ```powershell
    Get-Datastore | Select-Object Name, Type,
      @{N='FreeGB';E={[math]::Round($_.FreeSpaceGB)}},
      @{N='UsedPct';E={[math]::Round(100*(1-$_.FreeSpaceGB/$_.CapacityGB))}} |
      Sort-Object UsedPct -Descending | Format-Table -AutoSize
    ```

    ```text
    volume show -vserver <svm> -volume <volume> -fields size,available,percent-used
    storage aggregate show -fields size,availsize,percent-used
    ```

3. **Did something grow very fast?** Ransomware writes a lot. If files have new names or endings, go to the [ransomware playbook](ransomware-detection.md).

## Make Space

From safest to riskiest:

1. **Add space.** Grow the volume or LUN on the array, then the datastore: *Actions → Increase Datastore Capacity*. ONTAP: [Grow a volume](../../storage/products/netapp/ontap/operations/procedures.md#grow-a-volume)
2. **Move a VM away** with Storage vMotion. Take one without snapshots
3. **Delete files that you know,** such as old ISO images

When there is space again, open each stopped VM and answer its question with **Retry**. *Cancel* switches the VM off.

## Don't

!!! danger "Don't start with snapshots"
    Removing a snapshot needs free space too. Broadcom advises 1.5 times its size ([KB 392530](https://knowledge.broadcom.com/external/article/392530)). On a full datastore it can fail and stop the VM.

- **Don't delete `snapmirror` or `vserverdr` snapshots** on ONTAP. The copy at the other site needs them
- **Don't delete files just because no VM uses them.** They can belong to a template, a backup or another vCenter
- **Don't take a disk out of vSAN.** That makes it smaller

## vSAN

vSAN needs free space to repair itself, and it stops some work earlier than other datastores. Use [its own page](../../virtualization/vmware/topics/scenarios/vsan-capacity-alarm.md).

## Find the Cause

```powershell
Get-VM -Datastore '<datastore>' | Get-Snapshot |
  Sort-Object SizeGB -Descending | Select-Object -First 20 VM, Name, SizeGB, Created

Get-VM -Datastore '<datastore>' | Sort-Object UsedSpaceGB -Descending |
  Select-Object -First 20 Name, UsedSpaceGB, ProvisionedSpaceGB
```

## Verify

- [ ] At least 20% is free again, on the datastore **and** on the array
- [ ] No VM waits for an answer
- [ ] No VM needs consolidation
- [ ] You know what grew, and it has an owner

## See also

- [Datastore full, step by step](../../virtualization/vmware/topics/scenarios/datastore-full-capacity-alarm.md)
- [Snapshot Cleanup Runbook](../../virtualization/vmware/operations/runbooks/snapshot-cleanup.md)
- [Monitoring thresholds](../monitoring-thresholds/index.md)
- [Incident playbooks](index.md)
