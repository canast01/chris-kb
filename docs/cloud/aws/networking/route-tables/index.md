---
tags:
  - aws
  - networking
description: "AWS route tables: how AWS chooses a route, typical tables, blackhole routes, one-way traffic, and how to change routes safely."
---
# AWS Route Tables

<div class="kb-summary">
A route table says where traffic from a subnet goes. The most exact route wins. Many problems come from a missing way back, not from a missing way there.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

s: "Subnet"
t: "Route table"
l: "10.20.0.0/16\nlocal"
o: "10.0.0.0/8\nTransit Gateway"
n: "0.0.0.0/0\nNAT gateway"

s -> t
t -> l: "to the own VPC"
t -> o: "to the office"
t -> n: "everything else"
```

## Typical tables

| Subnet | Target | Way |
|---|---|---|
| All | Own VPC | `local` (always there) |
| Public | `0.0.0.0/0` | Internet gateway |
| Application | `0.0.0.0/0` | NAT gateway |
| Application | `10.0.0.0/8` | Transit Gateway |
| All private ones | S3 (prefix list `pl-…`) | [Gateway endpoint](../vpc-endpoints/index.md) |

A subnet has exactly one table. Without an assignment, it uses the **main** table. So keep the main table without a way to the internet, and assign a table to every subnet.

## Which route wins?

1. The most exact range: `10.1.2.0/24` wins over `10.0.0.0/8`.
2. With the same range, a static route wins over one learned from a VPN or Direct Connect.

## Look at it

```bash
aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=<subnet-id> \
  --query 'RouteTables[].Routes[].[DestinationCidrBlock||DestinationPrefixListId,GatewayId||NatGatewayId||TransitGatewayId||VpcPeeringConnectionId||NetworkInterfaceId,State,Origin]' --output table

# Routes that lead nowhere
aws ec2 describe-route-tables --filters Name=route.state,Values=blackhole --query 'RouteTables[].[RouteTableId,VpcId]' --output table
```

`blackhole` means that the target was deleted, for example a NAT gateway. Traffic is thrown away.

## Change a route

!!! warning "This works immediately, for the whole subnet"
    Save the current state first, so you can go back:
    `aws ec2 describe-route-tables --route-table-ids <route-table-id> > before.json`

```bash
aws ec2 create-route  --route-table-id <route-table-id> --destination-cidr-block 10.0.0.0/8 --transit-gateway-id <tgw-id>
aws ec2 replace-route --route-table-id <route-table-id> --destination-cidr-block 0.0.0.0/0  --nat-gateway-id <nat-id>
```

Use `replace-route` instead of deleting and creating again. Then there's no gap.

## Problems

| What you see | Cause |
|---|---|
| Timeout, but the security group is right | No way **back**. Check the table at the target too |
| Works from one subnet, but not another | The other subnet has a different table |
| Learned routes are missing | Route propagation from the virtual private gateway is off |
| Transit Gateway: packets are lost | It has its **own** route tables. Look there as well |
| Peering doesn't work | A route is needed in both VPCs |
| Traffic goes through a firewall one way only | Turn on *appliance mode* for the Transit Gateway connection of the firewall VPC |

[Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html) checks the whole path, without sending a packet.

A table has space for 500 routes at first. That can be increased, up to 1,000. Combine ranges instead of adding many small ones.

## Sources

- [Route tables](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Route_Tables.html)
- [Order of routes](https://docs.aws.amazon.com/vpc/latest/userguide/route-tables-priority.html)

## See also

- [NAT gateway](../nat-gateway/index.md)
- [Subnets](../subnets/index.md)
