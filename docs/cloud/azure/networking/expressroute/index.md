---
tags:
  - azure
  - networking
description: "Azure ExpressRoute: how it is built, survive the loss of a location, order and connect a circuit, encrypt it, prepare for maintenance, and check both paths."
---
# ExpressRoute

<div class="kb-summary">
ExpressRoute is a private line between your data center and Azure. It doesn't go over the internet, but it isn't encrypted by itself.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

dc: "Your data\ncenter"
l1: "Location 1" {
  c1: "Circuit 1:\ntwo connections"
}
l2: "Location 2" {
  c2: "Circuit 2:\ntwo connections"
}
gw: "Gateway\n(all zones)"
v: "Virtual network"

dc -> l1.c1 -> gw
dc -> l2.c2 -> gw
gw -> v
```

## ExpressRoute or VPN?

| | ExpressRoute | [VPN](../vpn-gateway/index.md) |
|---|---|---|
| Way | Private line of a provider | Internet |
| Speed | 50 Mbps to 10 Gbps, with *Direct* up to 400 Gbps | Up to some Gbps |
| Delay | Even | Changes |
| Encrypted | **No**, you must add it | Yes |
| Ready after | Weeks | One day |

## One circuit isn't enough

A circuit has two connections, but both end **in the same building**. If this location fails, both are gone.

| Setup | Protects from | For |
|---|---|---|
| Standard: one circuit, one location | One broken router | Tests |
| High (*Metro*): one circuit, two locations in one city | Loss of one location | Normal use |
| Maximum: two circuits in two locations | Loss of a location and a circuit | Important systems |

A VPN as a reserve is cheaper than a second circuit. But it's slower: test whether your applications can live with that.

## Order and connect

1. Choose location and provider: [list](https://learn.microsoft.com/azure/expressroute/expressroute-locations).
2. Create the circuit:

```bash
az network express-route create --resource-group <rg> --name <circuit> --location <region> \
  --provider "<provider>" --peering-location "<location>" --bandwidth 1000 --sku-tier Standard --sku-family MeteredData
```

!!! warning "It costs money from this moment"
    Azure charges as soon as the service key exists, even if the line isn't ready yet. Create the circuit only when the provider can start.

3. Give the service key to the provider. Treat it like a password.
4. Wait until the provider is ready:

```bash
az network express-route show --resource-group <rg> --name <circuit> \
  --query "{azure:circuitProvisioningState, provider:serviceProviderProvisioningState}"
```

`Provisioned` must be there for the provider. Then set up the peering, often the provider does that:

```bash
az network express-route peering create --resource-group <rg> --circuit-name <circuit> --peering-type AzurePrivatePeering \
  --peer-asn 65020 --vlan-id 100 --primary-peer-subnet 192.168.15.16/30 --secondary-peer-subnet 192.168.15.20/30
```

5. Create a gateway (`ErGw1AZ` or larger, in `GatewaySubnet`), and connect it:

```bash
az network vpn-connection create --resource-group <rg> --name to-dc --vnet-gateway1 <gw> --express-route-circuit2 <circuit-id>
```

**Speed:** you can make it larger while it's running, but not smaller. For less you need a new circuit. The gateway has its own limit too.

## Encrypt it

| Way | For |
|---|---|
| TLS in the application | Always |
| VPN tunnel over the private peering | If everything must be encrypted |
| MACsec | Only with ExpressRoute Direct |

## Maintenance

Microsoft works on its routers from time to time, one side after the other. You get a message at least 14 days before, in **Service Health**. Set an alert there. So that nobody notices the maintenance:

- **Both** connections must be active, not only one.
- Your routers must accept longer BGP paths (AS path prepending). That's how Azure moves the traffic away.
- Firewalls must be able to handle that the answer comes over the other connection.
- Turn on BFD on your routers. Then they notice a failure in less than a second instead of up to three minutes.

## Check it every month

```bash
az network express-route get-stats --resource-group <rg> --name <circuit>
az network express-route list-route-tables --resource-group <rg> --name <circuit> --path primary --peering-name AzurePrivatePeering --output table
az network express-route list-route-tables --resource-group <rg> --name <circuit> --path secondary --peering-name AzurePrivatePeering --output table
```

Both paths must show the same routes. If the second one has been empty for months, nobody notices until the first one fails. Once a year, test a real failure with [Resiliency Validation](https://learn.microsoft.com/azure/expressroute/resiliency-validation).

Alerts for: BGP availability under 100 percent, bandwidth over 80 percent, and load of the gateway.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Provider state is `NotProvisioned` | Provider isn't finished | Ask them, with the service key |
| BGP doesn't start | VLAN, addresses or AS number are different | Compare both sides |
| Some networks are missing | More routes than allowed, or not announced | Combine routes. Over 4,000 (Premium 10,000), Azure ends the BGP session |
| Everything goes to the internet over the office | Office announces `0.0.0.0/0` | Is it wanted? If not, filter it |
| Slow | Gateway too small, or one single connection | Larger gateway, several connections at once |

## Sources

- [Overview](https://learn.microsoft.com/azure/expressroute/expressroute-introduction)
- [Build it safe from failure](https://learn.microsoft.com/azure/expressroute/design-architecture-for-resiliency)
- [Maintenance](https://learn.microsoft.com/azure/expressroute/planned-maintenance)
- [Encryption](https://learn.microsoft.com/azure/expressroute/expressroute-about-encryption)
- [BFD](https://learn.microsoft.com/azure/expressroute/expressroute-bfd)
- [Questions and limits](https://learn.microsoft.com/azure/expressroute/expressroute-faqs)

## See also

- [VPN Gateway](../vpn-gateway/index.md)
- [Virtual Network](../virtual-network/index.md)
