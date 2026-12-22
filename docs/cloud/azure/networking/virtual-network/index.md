---
tags:
  - azure
  - networking
description: "Azure virtual network: plan the address range, create it, connect networks with peering, choose DNS servers, and give servers a way to the internet."
---
# Virtual Network

<div class="kb-summary">
A virtual network is your own private network in Azure. Servers in it can talk to each other; nobody from outside can, unless you allow it.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

hub: "Hub\n10.0.0.0/22" {
  gw: "Gateway"
  fw: "Firewall"
}
a: "Application A\n10.0.8.0/22"
b: "Application B\n10.0.12.0/22"

hub <-> a: "peering"
hub <-> b: "peering"
a -> b: "not directly" {style.stroke-dash: 4}
```

## Plan the addresses first

Two networks with the **same addresses can never be connected**. This is hard to correct later. So:

1. Make a list of all ranges: offices, data centers, VPN users, other clouds.
2. Reserve one large block only for Azure, for example `10.100.0.0/14`.
3. Give every network a piece of it that isn't used anywhere else.
4. Leave room. Twice of what you need today is a good start.

You can't use `224.0.0.0/4`, `127.0.0.0/8`, `169.254.0.0/16`, `255.255.255.255/32` and `168.63.129.16/32`.

## Create

```bash
az network vnet create --resource-group <rg> --name <vnet> --location <region> --address-prefixes 10.100.8.0/22
az network vnet subnet create --resource-group <rg> --vnet-name <vnet> --name web \
  --address-prefixes 10.100.8.0/24 --network-security-group <nsg> --default-outbound-access false
```

A virtual network belongs to **one region**, but reaches over all its zones.

## A way to the internet

New networks are private: a server without a public address can't reach the internet by itself. Add a NAT gateway:

```bash
az network public-ip create --resource-group <rg> --name <ip> --sku StandardV2 --zone 1 2 3
az network nat gateway create --resource-group <rg> --name <nat> --sku StandardV2 --public-ip-addresses <ip> --zone 1 2 3
az network vnet subnet update --resource-group <rg> --vnet-name <vnet> --name web --nat-gateway <nat>
```

All servers in the subnet then have the same known address outside. Older networks may still have the automatic way out. Don't rely on it: the address can change.

## Connect two networks

```bash
az network vnet peering create --resource-group <rg> --name hub-to-app --vnet-name <hub> \
  --remote-vnet <id-of-app-vnet> --allow-vnet-access --allow-forwarded-traffic --allow-gateway-transit
az network vnet peering create --resource-group <rg-app> --name app-to-hub --vnet-name <app> \
  --remote-vnet <id-of-hub-vnet> --allow-vnet-access --allow-forwarded-traffic --use-remote-gateways
```

- You need it **in both directions**. Both must say `Connected`.
- **It isn't passed on.** If A and B are both connected to the hub, A still can't reach B. For that you need a firewall in the hub and [routes](../route-tables/index.md), or a direct connection.
- `--use-remote-gateways` only works if the hub already has a gateway.
- Traffic between the networks costs money in both directions.

If you add an address range later, tell the other side: `az network vnet peering sync`. Until then it isn't reachable.

## DNS

By default, Azure answers names itself, at `168.63.129.16`. If you have your own DNS servers:

```bash
az network vnet update --resource-group <rg> --name <vnet> --dns-servers 10.100.0.4 10.100.0.5
```

- The servers learn this only after a **restart** or a renewed DHCP lease.
- Always enter two.
- Your own servers must forward names of [private endpoints](../private-endpoints/index.md) to `168.63.129.16`.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Peering is `Initiated` | The other side is missing | Create it there too |
| Peering is `Disconnected` | The other side was deleted | Delete and create both again |
| "Address spaces overlap" | Same addresses | Other range. For special cases there's [subnet peering](https://learn.microsoft.com/azure/virtual-network/how-to-configure-subnet-peering) |
| Server can't load updates | No way out | NAT gateway |
| Network can't be deleted | Something is still in it | Look at **Connected devices** |

## Sources

- [Virtual networks](https://learn.microsoft.com/azure/virtual-network/virtual-networks-overview)
- [Questions and answers](https://learn.microsoft.com/azure/virtual-network/virtual-networks-faq)
- [Peering](https://learn.microsoft.com/azure/virtual-network/virtual-network-peering-overview)
- [Way out to the internet](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)

## See also

- [Subnets](../subnets/index.md)
- [Route Tables](../route-tables/index.md)
