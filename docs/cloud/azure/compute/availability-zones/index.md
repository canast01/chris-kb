---
tags:
  - azure
  - compute
description: "Azure availability zones: zonal and zone-redundant, physical and logical zone numbers, build it, move an existing VM into a zone, and test a failure."
---
# Availability Zones

<div class="kb-summary">
A zone is one or more data centers with their own power, cooling and network. If you spread servers over zones, your application survives the loss of one.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

lb: "Load balancer\n(all zones)"
z1: "Zone 1" {
  a: "Web 1"
  p: "Database"
}
z2: "Zone 2" {
  b: "Web 2"
  s: "Database copy"
}

lb -> z1.a
lb -> z2.b
z1.p -> z2.s: "copies at once"
```

## Two kinds

| | Zonal | Zone-redundant |
|---|---|---|
| Where | In one zone that you choose | In several zones |
| Who acts if a zone fails | You | Azure |
| Examples | VM, Premium SSD v2 | Standard load balancer, ZRS storage, ZRS disk |

If you say nothing, a VM is **regional**: Azure puts it somewhere, and you don't know where.

## The same number isn't always the same place

Zone 1 in one subscription can be a different data center from zone 1 in another. This shows which is which:

```bash
az account list-locations --query "[?name=='westeurope'].availabilityZoneMappings" --output json
```

Compare `physicalZone` if two subscriptions work together.

## Build it

```bash
az vm list-skus --location <region> --size Standard_D2s_v5 --zone --output table

for z in 1 2; do
  az vm create --resource-group <rg> --name web$z --zone $z --image Ubuntu2404 --size Standard_D2s_v5 \
    --vnet-name <vnet> --subnet <subnet> --nsg "" --public-ip-address "" \
    --admin-username <name> --ssh-key-values ~/.ssh/id_ed25519.pub
done
```

Then add both to a [load balancer](../../networking/load-balancer/index.md) whose address is in all zones. Subnets always reach over all zones; you need no separate ones.

**Think of everything on the way:** the application, database, storage, NAT gateway, VPN gateway and firewall. One part in only one zone is enough to stop all.

**Enough power:** with two zones, one alone must carry the whole load. With three, two must.

## Speed between zones

It differs by region and by pair of zones, so don't rely on a general number. Measure it before you put a database that copies at once in two zones: [Test the latency between VMs](https://learn.microsoft.com/azure/virtual-network/virtual-network-test-latency).

## Move an existing VM

In the portal: the VM → **Availability + scale** → **Edit** next to the zone. Azure makes a copy in the zone. The VM is off for a while, and you need Owner rights the first time.

1. Take a backup, and write down the IP addresses, disks and extensions.
2. Is the size available in the zone?
3. Move, test, and only then delete the old VM and its disks.
4. Turn on backup and monitoring for the **new** VM.

There's also a way to give a stopped VM a zone directly. It was still a preview when we checked: [details](https://learn.microsoft.com/azure/virtual-machines/migrate-to-availability-zone).

## Test it

A setup that nobody has tested often doesn't work. In a quiet hour: stop all servers of one zone, and measure how long users notice it. [Azure Chaos Studio](https://learn.microsoft.com/azure/chaos-studio/chaos-studio-overview) can simulate the failure of a zone.

## Zones aren't a backup

A deleted file is deleted in all zones. And if the whole region fails, zones don't help. For that you need [Site Recovery](../../backup-dr/index.md) in a second region.

## Sources

- [What are availability zones?](https://learn.microsoft.com/azure/reliability/availability-zones-overview)
- [Regions with zones](https://learn.microsoft.com/azure/reliability/regions-list)
- [Move a VM into a zone](https://learn.microsoft.com/azure/virtual-machines/move-virtual-machines-regional-zonal-portal)

## See also

- [VM Scale Sets](../vm-scale-sets/index.md)
- [Azure Disk Snapshots](../../storage/disk-snapshots/index.md)
