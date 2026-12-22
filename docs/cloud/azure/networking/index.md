---
tags:
  - azure
  - networking
description: "Azure networking: how the parts fit together, which service for which task, what was retired, and links to all networking pages."
---
# Azure Networking

<div class="kb-summary">
The network in Azure: address ranges, rules for who may talk to whom, ways to the internet and connections to your own data center.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

office: "Your office"
hub: "Hub network" {
  gw: "VPN or\nExpressRoute"
  fw: "Firewall"
}
app: "Application network" {
  web: "Subnet: web"
  db: "Subnet: database"
}
user: "User"
lb: "Application\nGateway"

office -> hub.gw -> hub.fw -> app.web
user -> lb -> app.web -> app.db
```

## Which one do I need?

| Task | Use |
|---|---|
| A private network for your servers | [Virtual Network](virtual-network/index.md) with [subnets](subnets/index.md) |
| Allow or block traffic between servers | [Network Security Groups](network-security-groups/index.md) |
| Send traffic through a firewall | [Route Tables](route-tables/index.md) |
| Spread web requests, with HTTPS and web protection | [Application Gateway](application-gateway/index.md) |
| Spread any other TCP or UDP traffic | [Load Balancer](load-balancer/index.md) |
| Users all over the world | [Azure Front Door](https://learn.microsoft.com/azure/frontdoor/front-door-overview) |
| Connect the office over the internet | [VPN Gateway](vpn-gateway/index.md) |
| Connect the office with a private line | [ExpressRoute](expressroute/index.md) |
| Reach storage or a database without the internet | [Private Endpoints](private-endpoints/index.md) |
| Let servers go out to the internet | [NAT Gateway](https://learn.microsoft.com/azure/nat-gateway/nat-overview) |
| Find out why something isn't reachable | [Network Watcher](network-watcher/index.md) |

## Check these in your subscription

| What | State |
|---|---|
| Basic load balancer, Basic public IP address | Retired on September 30, 2025. Change to Standard |
| Application Gateway v1 | Retired on April 28, 2026. No support, can stop at any time |
| VPN gateways `VpnGw1` to `VpnGw5` without `AZ` | Retired on September 30, 2026. Check that yours were changed |
| Flow logs of network security groups | No new ones. They end on September 30, 2027. Use flow logs of the virtual network |
| Internet for VMs without any setting | New networks don't have it any more. Add a NAT gateway |

```bash
az network public-ip list --query "[?sku.name=='Basic'].{name:name, group:resourceGroup, ip:ipAddress}" --output table
az network lb list --query "[?sku.name=='Basic'].{name:name, group:resourceGroup}" --output table
az network application-gateway list --query "[?!ends_with(sku.tier, '_v2')].{name:name, tier:sku.tier}" --output table
```

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="virtual-network/">
  <strong>Virtual Network</strong>
  <span>Plan addresses, connect networks</span>
</a>

<a class="kb-card" href="subnets/">
  <strong>Subnets</strong>
  <span>Sizes, special names, delegation</span>
</a>

<a class="kb-card" href="network-security-groups/">
  <strong>Network Security Groups</strong>
  <span>Who may talk to whom</span>
</a>

<a class="kb-card" href="route-tables/">
  <strong>Route Tables</strong>
  <span>Which way traffic takes</span>
</a>

<a class="kb-card" href="load-balancer/">
  <strong>Load Balancer</strong>
  <span>Spread TCP and UDP</span>
</a>

<a class="kb-card" href="application-gateway/">
  <strong>Application Gateway</strong>
  <span>Spread web requests, HTTPS, WAF</span>
</a>

<a class="kb-card" href="azure-dns/">
  <strong>Azure DNS</strong>
  <span>Public and private names</span>
</a>

<a class="kb-card" href="private-endpoints/">
  <strong>Private Endpoints</strong>
  <span>Azure services with a private address</span>
</a>

<a class="kb-card" href="vpn-gateway/">
  <strong>VPN Gateway</strong>
  <span>Encrypted tunnel to the office</span>
</a>

<a class="kb-card" href="expressroute/">
  <strong>ExpressRoute</strong>
  <span>Private line to Azure</span>
</a>

<a class="kb-card" href="network-watcher/">
  <strong>Network Watcher</strong>
  <span>Find network problems</span>
</a>

</div>

## Sources

- [Networking services](https://learn.microsoft.com/azure/networking/fundamentals/networking-overview)
- [Hub and spoke](https://learn.microsoft.com/azure/architecture/networking/architecture/hub-spoke)

## See also

- [Networking commands](../cli-reference/networking/index.md)
- [Azure Compute](../compute/index.md)
