---
tags:
  - aws
  - networking
description: "AWS subnets: what makes a subnet public, which sizes to choose, which five addresses are reserved, and what to do if no addresses are left."
---
# AWS Subnets

<div class="kb-summary">
A subnet is part of a VPC in exactly one zone. It's public if its route table has a route to an internet gateway. The name doesn't matter.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: down

v: "VPC 10.20.0.0/16" {
  a: "Zone a" {
    p1: "public 10.20.0.0/24"
    a1: "app 10.20.16.0/20"
    d1: "db 10.20.4.0/24"
  }
  b: "Zone b" {
    p2: "public 10.20.1.0/24"
    a2: "app 10.20.32.0/20"
    d2: "db 10.20.5.0/24"
  }
  c: "Zone c" {
    p3: "public 10.20.2.0/24"
    a3: "app 10.20.48.0/20"
    d3: "db 10.20.6.0/24"
  }
}
```

## A good plan

Three zones, and in each zone three subnets:

| Subnet | What's inside | Route to the internet |
|---|---|---|
| Public | Load balancer, NAT gateway | Internet gateway |
| Application | Servers, containers, Lambda | NAT gateway |
| Database | RDS, cache | None |

Leave space between the ranges for later.

## Sizes

AWS reserves **five addresses** in each subnet: the first four and the last one.

| Size | Usable addresses | For |
|---|---|---|
| `/28` | 11 | The smallest one possible, such as Transit Gateway connections |
| `/27` | 27 | The smallest for a load balancer, which needs 8 free addresses |
| `/24` | 251 | Public subnets, databases |
| `/20` | 4,091 | Applications, EKS, Lambda |

You can't change the size later. You can only create a new subnet and move.

## No free addresses

```bash
aws ec2 describe-subnets --query 'sort_by(Subnets,&AvailableIpAddressCount)[:10].[SubnetId,CidrBlock,AvailableIpAddressCount,Tags[?Key==`Name`]|[0].Value]' --output table

# Who uses the addresses?
aws ec2 describe-network-interfaces --filters Name=subnet-id,Values=<subnet-id> \
  --query 'NetworkInterfaces[].[PrivateIpAddress,InterfaceType,Status,Description]' --output table
```

- Remove network interfaces with the status `available`, if nobody needs them.
- Add another range to the VPC, and create new subnets in it. For EKS, there's a range such as `100.64.0.0/10` for the pods.
- Set an alarm before it's too late. Auto Scaling, EKS and updates of RDS need free addresses.

## Zones have different names

`eu-west-1a` in your account can be another data center than `eu-west-1a` in a different account. For comparing, use the zone **ID**:

```bash
aws ec2 describe-availability-zones --query 'AvailabilityZones[].[ZoneName,ZoneId]' --output table
```

Traffic between zones costs money in both directions.

## Is this subnet public?

```bash
aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=<subnet-id> \
  --query 'RouteTables[].Routes[].[DestinationCidrBlock,GatewayId,NatGatewayId]' --output table
```

- `0.0.0.0/0` to `igw-…`: public.
- `0.0.0.0/0` to `nat-…`: private, with a way out.
- An empty answer: the subnet uses the **main** route table of the VPC. Look there.

A server in a public subnet also needs a public address. Turn off automatic public addresses: `aws ec2 modify-subnet-attribute --subnet-id <subnet-id> --no-map-public-ip-on-launch`.

## Delete a subnet

`DependencyViolation` means that something is still inside. The command above with `describe-network-interfaces` shows what it is. The description often names the service.

## Sources

- [Subnet sizes](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html)
- [Subnets](https://docs.aws.amazon.com/vpc/latest/userguide/configure-subnets.html)

## See also

- [VPC](../vpc/index.md)
- [Route tables](../route-tables/index.md)
