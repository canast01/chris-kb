---
tags:
  - aws
  - networking
description: "Amazon VPC: plan the address range, choose between peering, Transit Gateway and PrivateLink, connect the office, and important limits."
---
# AWS VPC

<div class="kb-summary">
The address range is the most important decision, because overlapping networks can't be connected directly later. Plan it for all accounts and the office together.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

t: "Transit Gateway"
a: "VPC production\n10.20.0.0/16"
b: "VPC test\n10.21.0.0/16"
c: "VPC shared services\n10.22.0.0/16"
o: "Office\n10.0.0.0/16"

a -> t
b -> t
c -> t
o -> t: "VPN or\nDirect Connect"
```

## Plan addresses

- Use a private range: `10.0.0.0/8`, `172.16.0.0/12` or `192.168.0.0/16`.
- A VPC can have a size from `/28` to `/16`. A `/16` for production isn't too much, because containers need many addresses.
- Avoid `172.17.0.0/16`. Docker uses it, and some AWS services do too.
- Write down which range belongs to whom, in a table or in Amazon VPC IPAM.
- You can add more ranges later, but you can't change the first one.

## Show what's there

```bash
aws ec2 describe-vpcs --query 'Vpcs[].[VpcId,CidrBlock,IsDefault,Tags[?Key==`Name`]|[0].Value]' --output table
aws ec2 describe-subnets --filters Name=vpc-id,Values=<vpc-id> \
  --query 'Subnets[].[SubnetId,CidrBlock,AvailabilityZone,AvailableIpAddressCount]' --output table
```

Every Region has a **default VPC** with public subnets only. Don't use it for production.

## Connect networks

| Way | For | Remember |
|---|---|---|
| Peering | Two or three VPCs | Not passed on: if A is connected to B, and B to C, A still can't reach C |
| **Transit Gateway** | Many VPCs and the office | Costs per connection and per GB |
| PrivateLink | Offer one service, not the whole network | Also works with overlapping addresses |
| VPN | Office, quickly and cheaply | Two tunnels. Use both |
| Direct Connect | Office, constant speed | Takes weeks to order. Not encrypted by itself. Add a second line or a VPN |

All ways need three things: the connection, **routes on both sides**, and open security groups.

## Two DNS settings

Private names only work if both are on. Endpoints and private zones need them:

```bash
aws ec2 modify-vpc-attribute --vpc-id <vpc-id> --enable-dns-support
aws ec2 modify-vpc-attribute --vpc-id <vpc-id> --enable-dns-hostnames
```

The DNS server of a VPC is the base address plus two, for example `10.20.0.2`, and also `169.254.169.253`.

## VPN to the office

```bash
aws ec2 describe-vpn-connections \
  --query 'VpnConnections[].VgwTelemetry[].[OutsideIpAddress,Status,StatusMessage,LastStatusChange]' --output table
```

| Problem | Check |
|---|---|
| Tunnel `DOWN` | Shared key, encryption settings, and UDP 500 and 4500 at the office firewall |
| Tunnel `UP`, but no traffic | Route to the office in the [route table](../route-tables/index.md), and the way back at the office |
| Small packets work, large ones don't | Packet size. Set the TCP MSS at the office router to 1379 or lower |
| Fails now and then | AWS replaces a tunnel during maintenance. Use both |

## Limits

| Limit | At first |
|---|---|
| VPCs per Region | 5 |
| Address ranges per VPC | 5 |
| Subnets per VPC | 200 |
| Active peerings per VPC | 50 |

You can ask for more in Service Quotas.

## Sources

- [VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html)
- [Address ranges of a VPC](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-cidr-blocks.html)
- [Ways to connect VPCs](https://docs.aws.amazon.com/whitepapers/latest/building-scalable-secure-multi-vpc-network-infrastructure/welcome.html)

## See also

- [Subnets](../subnets/index.md)
- [VPC commands](../../cli-reference/vpc/index.md)
