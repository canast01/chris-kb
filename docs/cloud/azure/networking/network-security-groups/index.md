---
tags:
  - azure
  - networking
description: "Azure network security groups: order of the rules, built-in rules, write good rules with tags and groups, block traffic between servers, and find the rule that blocks."
---
# Network Security Groups

<div class="kb-summary">
A network security group (NSG) is a list of rules: who may talk to whom, on which port. It belongs to a subnet or a network card.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

i: "Internet"
s: "Rules of\nthe subnet"
n: "Rules of the\nnetwork card"
vm: "VM"

i -> s: "in"
s -> n: "allowed"
n -> vm: "allowed"
```

## How it decides

1. Rules are read from the **smallest number to the largest**. The first one that fits counts; the rest is ignored.
2. Inbound: first the subnet, then the network card. **Both must allow it.** Outbound the other way round.
3. Answers are always allowed. You don't need a rule for the way back.
4. Rules apply only to **new** connections. An open one stays open if you change a rule.

## Built-in rules

You can't delete them, but your own rules come first.

| Number | Direction | What |
|---|---|---|
| 65000 | In and out | Everything inside the virtual network is **allowed** |
| 65001 | In | Azure load balancer is allowed |
| 65001 | Out | Everything to the internet is **allowed** |
| 65500 | In and out | All the rest is blocked |

Two things surprise many people:

- **All servers may talk to each other**, also over connected networks and VPN.
- **All servers may send anything to the internet.**

If you don't want that, add your own rule.

## Write rules

```bash
az network nsg create --resource-group <rg> --name nsg-database
az network asg create --resource-group <rg> --name asg-web
az network asg create --resource-group <rg> --name asg-database

az network nsg rule create --resource-group <rg> --nsg-name nsg-database --name allow-web-to-sql \
  --priority 200 --direction Inbound --access Allow --protocol Tcp \
  --source-asgs asg-web --destination-asgs asg-database --destination-port-ranges 1433

az network nsg rule create --resource-group <rg> --nsg-name nsg-database --name allow-loadbalancer \
  --priority 4000 --direction Inbound --access Allow --protocol '*' \
  --source-address-prefixes AzureLoadBalancer --destination-port-ranges '*'

az network nsg rule create --resource-group <rg> --nsg-name nsg-database --name deny-all-in \
  --priority 4096 --direction Inbound --access Deny --protocol '*' \
  --source-address-prefixes '*' --destination-port-ranges '*'

az network vnet subnet update --resource-group <rg> --vnet-name <vnet> --name database --network-security-group nsg-database
```

The last rule blocks everything that you haven't allowed. **First look at the flow logs** to see what's needed, otherwise you stop the application.

## Good habits

- **Groups instead of addresses:** an application security group (ASG) contains servers. If a new server joins, no rule has to change.
- **Tags instead of lists:** `Storage.WestEurope`, `AzureMonitor`, `Sql`. Microsoft keeps the addresses up to date. But a tag means the service of **all** customers, not only yours.
- **One NSG for each subnet.** Avoid a second one at the network card. It makes searching for mistakes difficult.
- **Leave gaps** between the numbers: 200, 210, 220.
- **Never** open port 22 or 3389 to the internet. Use [Bastion](https://learn.microsoft.com/azure/bastion/bastion-overview) or [just-in-time access](https://learn.microsoft.com/azure/defender-for-cloud/just-in-time-access-overview).

Which rules are open to everybody? In **Resource Graph Explorer**:

```kusto
resources
| where type == "microsoft.network/networksecuritygroups"
| mv-expand rule = properties.securityRules
| extend p = rule.properties
| where p.direction == "Inbound" and p.access == "Allow"
| where p.sourceAddressPrefix in ("*", "Internet", "0.0.0.0/0")
| project name, resourceGroup, rule = rule.name, port = p.destinationPortRange, ports = p.destinationPortRanges
```

For rules for the whole company that nobody can override, there's [Azure Virtual Network Manager](https://learn.microsoft.com/azure/virtual-network-manager/concept-security-admins).

## Which rule blocks?

```bash
az network watcher test-ip-flow --resource-group <rg> --vm <vm> --direction Inbound --protocol TCP \
  --local 10.100.9.4:1433 --remote 10.100.8.5:50000
az network nic list-effective-nsg --resource-group <rg> --name <nic>
```

The first command answers `Allow` or `Deny` and names the rule. The VM must be running.

If the answer is `Allow` and it still doesn't work, it's not the NSG. Look at the firewall inside the VM, [routes](../route-tables/index.md) and whether the program listens at all.

## Where an NSG doesn't work

- Not on `GatewaySubnet`. It's not supported there.
- For [private endpoints](../private-endpoints/index.md) only after you've turned it on for the subnet.
- Application Gateway, Bastion and others need certain ports. If you forget them, the service fails.
- It knows addresses and ports, but not names like `github.com`. For that you need Azure Firewall.

## Sources

- [Network security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)
- [How rules are evaluated](https://learn.microsoft.com/azure/virtual-network/network-security-group-how-it-works)
- [Service tags](https://learn.microsoft.com/azure/virtual-network/service-tags-overview)
- [Application security groups](https://learn.microsoft.com/azure/virtual-network/application-security-groups)

## See also

- [Network Watcher](../network-watcher/index.md)
- [Subnets](../subnets/index.md)
