---
tags:
  - aws
  - networking
description: "AWS internet gateway: the four things a server needs for internet access, public addresses and their costs, IPv6, and errors when removing it."
---
# AWS Internet Gateway

<div class="kb-summary">
The internet gateway connects a VPC with the internet. It has no speed limit, can't fail alone, and needs no care. If something doesn't work, one of four other things is missing.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

i: "Internet"
g: "1. Internet gateway\nattached to the VPC"
r: "2. Route\n0.0.0.0/0 to igw"
a: "3. Public address"
s: "4. Security group\nallows the port"
e: "Server"

i -> g -> r -> a -> s -> e
```

## Check all four

```bash
aws ec2 describe-internet-gateways --query 'InternetGateways[].[InternetGatewayId,Attachments[0].VpcId,Attachments[0].State]' --output table

aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=<subnet-id> \
  --query 'RouteTables[].Routes[?DestinationCidrBlock==`0.0.0.0/0`]'

aws ec2 describe-instances --instance-ids <instance-id> \
  --query 'Reservations[].Instances[].[PublicIpAddress,SubnetId,SecurityGroups[].GroupId]'

aws ec2 describe-security-group-rules --filters Name=group-id,Values=<group-id> \
  --query 'SecurityGroupRules[].[IsEgress,IpProtocol,FromPort,ToPort,CidrIpv4]' --output table
```

If all four are right, look at the network ACL and at the firewall in the server.

## Create it

```bash
aws ec2 create-internet-gateway --query InternetGateway.InternetGatewayId --output text
aws ec2 attach-internet-gateway --internet-gateway-id <igw-id> --vpc-id <vpc-id>
aws ec2 create-route --route-table-id <route-table-id> --destination-cidr-block 0.0.0.0/0 --gateway-id <igw-id>
```

A VPC can only have one.

## Public addresses

The server itself only knows its private address. The gateway translates. So `ip addr` never shows the public one.

| Kind | After stop and start |
|---|---|
| Automatic | Changes |
| Elastic IP | Stays |

Each public IPv4 address costs money per hour, whether it's used or not. Find Elastic IPs without a use:

```bash
aws ec2 describe-addresses --query 'Addresses[?AssociationId==null].[PublicIp,AllocationId]' --output table
```

Before you release one, ask whether it's in a partner's firewall rule. You usually don't get it back.

## Does a server need a public address?

Mostly not. Put the servers into private subnets and use:

- a [load balancer](../elastic-load-balancer/index.md) for users
- a [NAT gateway](../nat-gateway/index.md) for updates
- [Session Manager](../../compute/systems-manager/index.md) for administration

**VPC Block Public Access** stops internet traffic for a whole account and Region, even if somebody makes a mistake with a route.

## IPv6

IPv6 addresses are all public, and there's no translation. For "only from inside to outside", use an **egress-only internet gateway** with the route `::/0`.

## Can't be removed

`detach-internet-gateway` fails with `DependencyViolation` as long as public addresses are used in the VPC, for example by a NAT gateway, a load balancer or an Elastic IP. Remove these first.

## Sources

- [Internet gateways](https://docs.aws.amazon.com/vpc/latest/userguide/VPC_Internet_Gateway.html)
- [VPC Block Public Access](https://docs.aws.amazon.com/vpc/latest/userguide/security-vpc-bpa.html)

## See also

- [Route tables](../route-tables/index.md)
- [Security groups](../security-groups/index.md)
