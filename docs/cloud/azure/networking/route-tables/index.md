---
tags:
  - azure
  - networking
description: "Azure route tables: how Azure chooses a route, send traffic through a firewall, special subnets where it fails, and check the effective routes."
---
# Route Tables

<div class="kb-summary">
A route table changes the way that traffic takes. Mostly you use it to send everything through a firewall.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Application A"
fw: "Firewall\n10.100.0.4"
b: "Application B"
net: "Internet"

a -> fw: "0.0.0.0/0"
fw -> net
fw -> b
b -> fw: "way back"
```

## How Azure chooses

1. **The most exact route wins.** For `10.100.9.4`, a route for `10.100.9.0/24` beats one for `10.0.0.0/8`.
2. If two are equally exact: **yours**, then BGP (from VPN or ExpressRoute), then the built-in ones.

This has a consequence: a route for `0.0.0.0/0` doesn't catch traffic to a connected network, because there's a more exact route for it. If that should go through the firewall too, you need an own route for this range.

## Send everything through a firewall

```bash
az network route-table create --resource-group <rg> --name rt-app --disable-bgp-route-propagation true

az network route-table route create --resource-group <rg> --route-table-name rt-app --name default \
  --address-prefix 0.0.0.0/0 --next-hop-type VirtualAppliance --next-hop-ip-address 10.100.0.4
az network route-table route create --resource-group <rg> --route-table-name rt-app --name to-app-b \
  --address-prefix 10.100.12.0/22 --next-hop-type VirtualAppliance --next-hop-ip-address 10.100.0.4

az network vnet subnet update --resource-group <rg> --vnet-name <vnet> --name web --route-table rt-app
```

It works **at once**, and open connections can break. Do it in a maintenance window, one subnet at a time. To go back: `az network vnet subnet update … --remove routeTable`.

- `--disable-bgp-route-propagation true`: routes from the office no longer reach this subnet, so that nothing goes around the firewall.
- **The way back must be the same.** If the answer takes another way, the firewall drops it. So put a route in the other network too.
- If the firewall is your own VM, turn on IP forwarding at its network card: `az network nic update --ip-forwarding true`, and in the operating system. For two of them, put a load balancer in front.

## Next hop

| Value | Meaning |
|---|---|
| `VirtualAppliance` | To a firewall or router with this address |
| `VirtualNetworkGateway` | To the VPN gateway |
| `VnetLocal` | Within the virtual network |
| `Internet` | Directly to the internet |
| `None` | Throw away |

## Careful with these subnets

| Subnet | Rule |
|---|---|
| `GatewaySubnet` | No `0.0.0.0/0`, and don't turn off BGP. The gateway fails otherwise |
| `AzureFirewallSubnet` | `0.0.0.0/0` must go to the internet |
| `AzureBastionSubnet` | No route table |
| Application Gateway v2 | `0.0.0.0/0` normally only to the internet. Exception: [private deployment](https://learn.microsoft.com/azure/application-gateway/application-gateway-private-deployment) |
| Kubernetes with `kubenet` | AKS writes its own routes into the table. Don't delete them |

[Private endpoints](../private-endpoints/index.md) make a very exact route (`/32`) and so go around the firewall. You must turn on network policies on their subnet, if you don't want that.

## Which route is used?

```bash
az network nic show-effective-route-table --resource-group <rg> --name <nic> --output table
az network watcher show-next-hop --resource-group <rg> --vm <vm> --source-ip 10.100.8.4 --dest-ip 8.8.8.8
```

The first shows everything that's active at this network card. `Invalid` means that a better route replaced it. The VM must be running.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| No internet after the change | Firewall doesn't allow it, or is off | Read the logs of the firewall |
| Connection starts, then hangs | Way back is different | Route on the other side |
| Office not reachable | BGP turned off, and no own route | Add a route for the office to the firewall |
| VPN down | Route table on `GatewaySubnet` | Remove `0.0.0.0/0` there |
| Windows isn't activated | Activation can't get out | Allow it in the firewall: `azkms.core.windows.net`, port 1688 |

## Sources

- [Routes in virtual networks](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview)
- [Find routing problems](https://learn.microsoft.com/azure/virtual-network/diagnose-network-routing-problem)
- [Azure Firewall in hub and spoke](https://learn.microsoft.com/azure/firewall/tutorial-hybrid-portal)

## See also

- [Virtual Network](../virtual-network/index.md)
- [VPN Gateway](../vpn-gateway/index.md)
