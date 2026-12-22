---
tags:
  - azure
  - networking
description: "Azure subnets: how many addresses you really get, sizes for special subnets, delegation, count free addresses, and change or delete a subnet."
---
# Subnets

<div class="kb-summary">
A subnet is a part of a virtual network. You give each group of servers its own, because rules and routes belong to the subnet.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

v: "Virtual network 10.100.8.0/22" {
  a: "web\n10.100.8.0/24"
  b: "database\n10.100.9.0/24"
  c: "endpoints\n10.100.10.0/26"
}
n: "Security rules"
r: "Routes"

n -> v.a
r -> v.a
```

## How many addresses?

Azure keeps **five** in every subnet: the first four and the last.

| Size | Addresses | For you |
|---|---|---|
| `/29` (smallest) | 8 | 3 |
| `/28` | 16 | 11 |
| `/27` | 32 | 27 |
| `/26` | 64 | 59 |
| `/24` | 256 | 251 |

A subnet reaches over all zones of the region. You don't need one for each zone.

## Special subnets

Some services need a subnet for themselves. For these, the **name must be exactly like this**:

| Name | For | At least |
|---|---|---|
| `GatewaySubnet` | VPN and ExpressRoute gateway | `/27` |
| `AzureBastionSubnet` | Bastion | `/26` |
| `AzureFirewallSubnet` | Azure Firewall | `/26` |
| `RouteServerSubnet` | Route Server | `/26` |

Any name, but also alone in its subnet: [Application Gateway](../application-gateway/index.md) (`/24` recommended), and DNS Private Resolver (`/28`, one for each direction).

Kubernetes needs many addresses if every pod gets one from the subnet. Calculate that before you start.

## Create

```bash
az network vnet subnet create --resource-group <rg> --vnet-name <vnet> --name database \
  --address-prefixes 10.100.9.0/24 --network-security-group <nsg> --route-table <routes> \
  --default-outbound-access false
```

With `--default-outbound-access false`, servers go out only the way you've chosen. That's right for almost all subnets.

## Delegation

Some services, for example PostgreSQL or App Service, want a subnet only for themselves. That's called delegation:

```bash
az network vnet subnet update --resource-group <rg> --vnet-name <vnet> --name <subnet> \
  --delegations Microsoft.DBforPostgreSQL/flexibleServers
```

Other things can't be in this subnet then.

## Are there free addresses?

In the portal: the virtual network → **Subnets** → column **Available IPs**. The same for a script:

```bash
az rest --method get --query "value[].{subnet:id, used:currentValue, limit:limit}" --output table \
  --url "https://management.azure.com/<vnet-id>/usages?api-version=2024-05-01"
```

`<vnet-id>` is the whole ID, without the first `/`. Look for more space at 80 percent. Scale sets and Kubernetes stop growing if there are none left.

## Change it

- **Larger or smaller:** only if the subnet is empty. If it isn't, you can add a second range to many subnets: [Several ranges](https://learn.microsoft.com/azure/virtual-network/how-to-multiple-prefixes-subnet).
- **Move a VM:** possible within the same virtual network. Change the subnet at its network card; the VM restarts. Into another virtual network, you must create the VM again.
- **Delete:** first everything in it must be gone. This shows what's there:

```bash
az network vnet subnet show --resource-group <rg> --vnet-name <vnet> --name <subnet> \
  --query "{devices:ipConfigurations[].id, endpoints:privateEndpoints[].id, links:serviceAssociationLinks[].linkedResourceType, delegation:delegations[].serviceName}"
```

## Service endpoint or private endpoint?

| | Service endpoint | Private endpoint |
|---|---|---|
| Address of the service | Stays public | Private, in your subnet |
| Works from the office | No | Yes |
| Costs | Nothing | Per hour and data |
| Recommended | For simple cases | For important data |

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `SubnetIsFull` | No free addresses | Second range or new subnet |
| `InUseSubnetCannotBeDeleted` | Something is still in it, often a load balancer or an endpoint | Command above |
| `NetcfgSubnetRangesOverlap` | Range is used in another subnet | Other range |
| Can't be changed: "delegated" | A service owns it | First remove the service |

## Sources

- [Subnets](https://learn.microsoft.com/azure/virtual-network/virtual-network-manage-subnet)
- [Reserved addresses](https://learn.microsoft.com/azure/virtual-network/virtual-networks-faq)
- [Delegation](https://learn.microsoft.com/azure/virtual-network/subnet-delegation-overview)
- [Services that need a subnet](https://learn.microsoft.com/azure/virtual-network/virtual-network-for-azure-services)

## See also

- [Network Security Groups](../network-security-groups/index.md)
- [Private Endpoints](../private-endpoints/index.md)
