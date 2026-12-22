---
tags:
  - azure
  - cli
  - networking
description: "Azure CLI commands for networking: test a connection, effective firewall rules and routes, networks and subnets, NSG rules, and NAT Gateway."
---
# Azure CLI — Networking

<div class="kb-summary">
Look at networks, firewall rules and routes, and test why a connection doesn't work. The tests at the top answer most questions.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM"
nsg: "NSG of the network card\nand of the subnet"
rt: "Route table"
fw: "Firewall or\nNAT Gateway"
t: "Target"

vm -> nsg -> rt -> fw -> t
```

## Why doesn't the connection work?

```bash
# Does a rule block it? Shows the name of the rule
az network watcher test-ip-flow --resource-group <rg> --vm <vm> --direction Outbound \
  --protocol TCP --local 10.0.1.4:60000 --remote 10.0.2.5:443

# Where do the packets go?
az network watcher show-next-hop --resource-group <rg> --vm <vm> \
  --source-ip 10.0.1.4 --dest-ip 10.0.2.5

# Try the whole path
az network watcher test-connectivity --resource-group <rg> --source-resource <vm> \
  --dest-address 10.0.2.5 --dest-port 443
```

`test-connectivity` needs the Network Watcher extension on the VM.

All rules and routes that really apply to a network card, from the NSG, peerings and VPN:

```bash
az network nic list-effective-nsg --resource-group <rg> --name <nic>
az network nic show-effective-route-table --resource-group <rg> --name <nic> --output table
```

Both work only while the VM is running.

## Networks and subnets

```bash
az network vnet list --query "[].{name:name, group:resourceGroup, ranges:join(', ', addressSpace.addressPrefixes)}" --output table
az network vnet subnet list --resource-group <rg> --vnet-name <vnet> \
  --query "[].{name:name, range:addressPrefix, nsg:networkSecurityGroup.id, routes:routeTable.id, nat:natGateway.id}" --output table

# Are both sides of a peering connected?
az network vnet peering list --resource-group <rg> --vnet-name <vnet> \
  --query "[].{name:name, state:peeringState, forwarded:allowForwardedTraffic}" --output table
```

```bash
az network vnet create --resource-group <rg> --name vnet-shop --address-prefixes 10.20.0.0/16
az network vnet subnet create --resource-group <rg> --vnet-name vnet-shop --name snet-app \
  --address-prefixes 10.20.1.0/24 --network-security-group <nsg> --default-outbound false
```

Azure keeps five addresses in each subnet for itself. A /29 leaves only three for you.

## New networks have no internet access

In the past, a VM without a public address could reach the internet by itself. With the network API versions from after March 31, 2026, **new** networks no longer do that. Old networks stay as they are. Which behavior you get depends on the version of your tool, so choose it yourself with `--default-outbound false`, and give the subnet a NAT Gateway:

```bash
az network public-ip create --resource-group <rg> --name pip-nat --sku Standard --allocation-method Static
az network nat gateway create --resource-group <rg> --name nat-shop --public-ip-addresses pip-nat --idle-timeout 4
az network vnet subnet update --resource-group <rg> --vnet-name vnet-shop --name snet-app --nat-gateway nat-shop
```

## Firewall rules (NSG)

```bash
az network nsg rule list --resource-group <rg> --nsg-name <nsg> --include-default \
  --query "sort_by([].{prio:priority, name:name, dir:direction, access:access, from:sourceAddressPrefix, port:destinationPortRange}, &prio)" --output table

az network nsg rule create --resource-group <rg> --nsg-name <nsg> --name allow-ssh-from-admin \
  --priority 200 --direction Inbound --access Allow --protocol Tcp \
  --source-address-prefixes 10.1.5.0/24 --destination-port-ranges 22
```

- The lowest number wins.
- **Always give a source.** Without `--source-address-prefixes`, the rule is open for everybody.
- Rules in the subnet **and** on the network card have to allow the traffic.
- Replies are allowed automatically.

Rules that are open to the whole internet:

```bash
az network nsg list --query "[].{nsg:name, open:securityRules[?access=='Allow' && direction=='Inbound' && (sourceAddressPrefix=='*' || sourceAddressPrefix=='Internet' || sourceAddressPrefix=='0.0.0.0/0')].name}" --output json
```

## Public addresses

```bash
az network public-ip list --query "[].{name:name, ip:ipAddress, sku:sku.name, used:ipConfiguration.id}" --output table
```

An empty `used` means that no network card or load balancer has it. A NAT Gateway shows up in a different field, so check before you delete an address. You can't get the same address back.

## Sources

- [Network Watcher: IP flow verify](https://learn.microsoft.com/azure/network-watcher/ip-flow-verify-overview)
- [Default outbound access](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)
- [Network security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview)

## See also

- [Network Watcher](../../networking/network-watcher/index.md)
- [Network security groups](../../networking/network-security-groups/index.md)
