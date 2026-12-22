---
tags:
  - azure
  - compute
description: "Azure availability sets: fault domains and update domains, when they still make sense, check the distribution, and move to a flexible scale set."
---
# Availability Sets

<div class="kb-summary">
An availability set spreads VMs over different racks in one data center. It's the older way. For new systems, use zones or a scale set.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

lb: "Load balancer"
f0: "Rack 0" {
  a: "VM 1"
}
f1: "Rack 1" {
  b: "VM 2"
}

lb -> f0.a
lb -> f1.b
```

## Do you still need it?

| Situation | Use |
|---|---|
| New system, region has zones | [Availability Zones](../availability-zones/index.md) |
| New system, region has no zones | [Scale set](../vm-scale-sets/index.md) with flexible orchestration |
| Existing availability set that works | Leave it |
| VMs must be very close to each other | Availability set or proximity placement group |

Microsoft recommends flexible scale sets instead of availability sets.

## Two words

- **Fault domain:** servers that share power and a network switch. At most 3, in some regions 2. If a rack fails, only the VMs in this domain fail.
- **Update domain:** VMs that Azure may restart at the same time for maintenance. At most 20. Azure restarts only one update domain at a time.

## Create

```bash
az vm availability-set create --resource-group <rg> --name <set> \
  --platform-fault-domain-count 2 --platform-update-domain-count 5

az vm create --resource-group <rg> --name <vm> --availability-set <set> --image Ubuntu2404 \
  --size Standard_D2s_v5 --vnet-name <vnet> --subnet <subnet> --nsg "" --public-ip-address "" \
  --admin-username <name> --ssh-key-values ~/.ssh/id_ed25519.pub
```

- A VM joins the set **only when it's created**. Later it isn't possible.
- One set for each role: web servers in one, database servers in another. Otherwise all web servers could be in the same rack.
- A set and a zone together aren't possible.
- With a single VM in the set, you gain nothing.

## Who is where?

```bash
for vm in $(az vm list --resource-group <rg> --query "[?availabilitySet!=null].name" --output tsv); do
  az vm get-instance-view --resource-group <rg> --name "$vm" \
    --query "{name:name, faultDomain:instanceView.platformFaultDomain, updateDomain:instanceView.platformUpdateDomain}" --output tsv
done
```

If both database servers have the same number, one broken rack stops both.

## Change to a scale set or zones

There's no button for it. Two ways:

1. **Side by side (better):** build new VMs in the scale set or in zones, move the data, change the load balancer, and later delete the old ones.
2. **Build again from the same disks:** delete the VM, keep disks and network card, and create a new VM with them. The VM is off meanwhile. First check that the disks and the network card have the delete option "Detach", and take a [snapshot](../../storage/disk-snapshots/index.md).

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `AllocationFailed` when starting or resizing | The set is tied to certain hardware | Stop **all** VMs in the set with `deallocate`, then resize and start |
| Size isn't offered | Same cause | Same solution |
| VM can't be added | Only possible when creating | Create the VM again |

## Sources

- [Overview](https://learn.microsoft.com/azure/virtual-machines/availability-set-overview)
- [Change to flexible scale sets](https://learn.microsoft.com/azure/virtual-machine-scale-sets/flexible-virtual-machine-scale-sets-migration-resources)
- [Allocation failures](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/allocation-failure)

## See also

- [Availability Zones](../availability-zones/index.md)
- [VM Scale Sets](../vm-scale-sets/index.md)
