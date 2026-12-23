---
tags:
  - azure
  - architecture
description: "How Azure works: the way of a command, levels and inheritance, regions and zones, the hub and spoke network, and what happens when a part fails."
---
# Azure — How It Works

<div class="kb-summary">
Everything in Azure goes through one door: Azure Resource Manager. It checks who you are, what you may do, and whether a rule forbids it.

*Applies to: Azure*
</div>

## The way of a command

```d2
direction: right

u: "Portal, CLI,\nTerraform"
e: "Entra ID:\nwho are you?"
a: "Resource Manager"
r: "Role:\nmay you?"
p: "Policy:\nis it allowed?"
x: "Service creates it"
l: "Activity log"

u -> e: "sign in"
u -> a: "request + token"
a -> r -> p -> x
a -> l
```

It doesn't matter which tool you use. So a rule that applies in the portal also applies in Terraform. Three different errors come from three places:

| Error | Comes from | Go to |
|---|---|---|
| `AADSTS…` | Sign-in | [Authentication](../../security/authentication/index.md) |
| `AuthorizationFailed` | Role is missing | [Azure RBAC](../../identity/rbac/index.md) |
| `RequestDisallowedByPolicy` | Rule | [Azure Policy](../../governance/azure-policy/index.md) |

**Two kinds of access:** with *Contributor* you may manage a storage account or a VM (*control plane*). To read files in it or log on to the system, you need other rights (*data plane*).

## Levels

Tenant → [management groups](../../governance/management-groups/index.md) → [subscriptions](../../governance/subscriptions/index.md) → resource groups → resources.

- Roles and policies are inherited from top to bottom. You can't take away an inherited role further down.
- Tags are **not** inherited.
- If you delete a resource group, everything in it is gone. So put in it only what lives and dies together.
- The region of a resource group is only where its description is stored. Resources may be in other regions.

## Regions and zones

| Word | Means | Protects against |
|---|---|---|
| Region | One or more data centers near each other | |
| Availability zone | Separate buildings with their own power, some kilometers apart | Failure of a building |
| Paired region | Second region for some services, usually far away | Failure of a region |

- Not every region has zones, and newer ones often have no pair. So choose the second region yourself.
- The number of a zone is different in each subscription: zone 1 for you may be zone 3 for somebody else.
- **Without zones, you have only one building.** A single VM with a Premium disk isn't enough for important services.

More: [Availability Zones](../../compute/availability-zones/index.md).

## The usual network

```d2
direction: right

o: "Office"
hub: "Hub:\nfirewall, VPN,\nBastion, DNS"
s1: "Spoke:\nshop"
s2: "Spoke:\naccounting"
i: "Internet"

o -> hub: "VPN or\nExpressRoute"
hub -> i
s1 -> hub: "peering"
s2 -> hub: "peering"
```

Shared things are in the *hub*, each application has its own *spoke*. Spokes **can't** talk to each other directly, because peering isn't passed on. If they should, the way goes through the firewall in the hub, with a [route](../../networking/route-tables/index.md).

New networks have **private subnets** as standard since the interfaces released after March 31, 2026: VMs can't reach the internet without a NAT gateway, firewall or load balancer.

## What Microsoft does, what you do

Microsoft keeps the platform running. **Backup, updates in the VM, rights and a second region are your job.** If you delete a disk without a backup, nobody can bring it back.

## Sources

- [Resource Manager](https://learn.microsoft.com/azure/azure-resource-manager/management/overview)
- [Zones](https://learn.microsoft.com/azure/reliability/availability-zones-overview)
- [Region pairs](https://learn.microsoft.com/azure/reliability/regions-paired)
- [Hub and spoke](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke)

## See also

- [Azure Architecture — Design Standards](../design-standards/index.md)
- [Azure Virtual Network](../../networking/virtual-network/index.md)
