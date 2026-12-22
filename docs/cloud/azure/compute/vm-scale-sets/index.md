---
tags:
  - azure
  - compute
description: "Azure VM Scale Sets: flexible or uniform, create one over three zones, scale by load, repair sick servers by themselves, and roll out a new image."
---
# VM Scale Sets

<div class="kb-summary">
A scale set manages many VMs as a group: it creates new ones when there's much to do, removes them later, and replaces broken ones.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

m: "Load over 70%"
a: "Autoscale"
s: "Scale set" {
  v1: "VM"
  v2: "VM"
  v3: "new VM"
}
lb: "Load balancer"

m -> a -> s: "one more"
lb -> s: "spreads requests"
```

## Flexible or uniform?

You choose when you create it, and **can't change it later**.

| | Flexible (recommended) | Uniform |
|---|---|---|
| VMs | Normal VMs, also different sizes | All the same |
| Largest number | 1,000 | 1,000 |
| Normal `az vm` commands, Azure Backup | Yes | No |
| Add an existing VM | Yes | No |

## Does your application fit?

Servers can disappear at any time. So files, sessions and logs must be **outside** the VM: in a database, a cache or a storage account. If that isn't the case, first use a scale set only for repair and zones, without automatic scaling.

## Create

```bash
az vmss create --resource-group <rg> --name <set> --orchestration-mode Flexible \
  --image <image-id> --vm-sku Standard_D2s_v5 --instance-count 3 --zones 1 2 3 \
  --vnet-name <vnet> --subnet <subnet> --admin-username <name> --ssh-key-values ~/.ssh/id_ed25519.pub

az vmss list-instances --resource-group <rg> --name <set> --output table
```

Take an [own image](../images/index.md) with everything already installed. If a new VM first has to install software for ten minutes, scaling comes too late.

## Scale by load

```bash
az monitor autoscale create --resource-group <rg> --name <autoscale> --resource <set> \
  --resource-type Microsoft.Compute/virtualMachineScaleSets --min-count 3 --max-count 10 --count 3

az monitor autoscale rule create --resource-group <rg> --autoscale-name <autoscale> \
  --condition "Percentage CPU > 70 avg 5m" --scale out 2 --cooldown 5
az monitor autoscale rule create --resource-group <rg> --autoscale-name <autoscale> \
  --condition "Percentage CPU < 30 avg 10m" --scale in 1 --cooldown 10
```

- **Always make both rules.** Without the second one, the number only grows, and so does the bill.
- Keep a large gap between the two limits. Otherwise the number goes up and down all the time.
- `--max-count` protects your budget. `--min-count` must be enough if one zone fails.
- You know when much happens? Add a schedule: `az monitor autoscale profile create`.

## Repair by itself

The scale set must know if the application works. For that it needs the Application Health extension or a probe of the load balancer. Then:

```bash
az vmss update --resource-group <rg> --name <set> --enable-automatic-repairs true --automatic-repairs-grace-period 30
```

A sick VM is **deleted and replaced**, and its logs are gone with it. Send logs to a Log Analytics workspace. The waiting time can be 10 to 90 minutes. Choose more than your application needs to start; otherwise the scale set replaces healthy servers for ever.

The page that the probe asks shouldn't check the database. If it does, a short database problem makes all servers "sick" at once.

## New version of the image

1. Create the new image version and test it with a single VM.
2. Change the scale set to it.
3. Replace the VMs a few at a time, and look at errors between the groups.

| Method | How |
|---|---|
| Manual | You update single instances |
| Rolling | Azure does it in groups and stops if too many are sick |
| Automatic | All at once, in any order. Not for production |

```bash
az vmss update --resource-group <rg> --name <set> --set virtualMachineProfile.storageProfile.imageReference.id=<new-image-id>
az vmss update-instances --resource-group <rg> --name <set> --instance-ids <instance>
```

To go back, set the old image again. So don't delete the old version yet.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Doesn't grow | Maximum reached, quota, or Azure has no room | **Scaling** → **Run history** |
| VMs are replaced again and again | Probe is wrong or waiting time is too short | Turn off the repair, look at one VM |
| New VMs behave differently | Somebody changed old ones by hand | Always change the image or the model |
| Number jumps up and down | Limits too close together | Larger gap, longer cooldown |

## Sources

- [Flexible and uniform](https://learn.microsoft.com/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-orchestration-modes)
- [Automatic repair](https://learn.microsoft.com/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-automatic-instance-repairs)
- [Upgrade methods](https://learn.microsoft.com/azure/virtual-machine-scale-sets/virtual-machine-scale-sets-upgrade-policy)
- [Advice for autoscale](https://learn.microsoft.com/azure/azure-monitor/autoscale/autoscale-best-practices)

## See also

- [VM Images](../images/index.md)
- [Load Balancer](../../networking/load-balancer/index.md)
