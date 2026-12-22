---
tags:
  - aws
  - networking
description: "AWS NAT gateway: regional or one per zone, find connection problems and used-up ports with CloudWatch, idle timeouts, and lower costs."
---
# AWS NAT Gateway

<div class="kb-summary">
A NAT gateway lets servers in private subnets reach the internet, but nobody from outside can reach them. It costs money per hour and per GB, so send S3 traffic through a free endpoint.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

s: "Server\n10.20.16.10"
r: "Route\n0.0.0.0/0"
n: "NAT gateway\nElastic IP"
i: "Internet gateway"
w: "Update server"

s -> r -> n -> i -> w
w -> n: "only answers" {style.stroke-dash: 4}
```

## Regional or zonal?

| | Regional | Zonal |
|---|---|---|
| Zones | Grows into all zones that you use | One. Create one for each zone |
| Public subnet needed | No | Yes |
| Route tables | The same for all zones | One for each zone |
| Private NAT (without internet) | No | Yes |

For new networks, the **regional** one is simpler. It can take up to 60 minutes until it covers a new zone. Until then, the traffic goes through another zone.

With zonal gateways, send each zone through its **own** gateway. Otherwise a failed zone also cuts off the others, and you pay for traffic between zones.

## Doesn't work

1. State: `aws ec2 describe-nat-gateways --query 'NatGateways[].[NatGatewayId,State,FailureMessage,VpcId]' --output table`
2. Does the private subnet have the route `0.0.0.0/0` to `nat-…`?
3. A zonal gateway has to be in a **public** subnet, with a route to the internet gateway. This is the most common mistake.
4. Does the security group of the server allow outgoing traffic?
5. Does the network ACL allow the return ports 1024-65535?

Test from the server: `curl -s https://checkip.amazonaws.com` shows the address of the NAT gateway. Ping may be blocked by the other side, so don't rely on it.

## Connections break

| Metric | Meaning | Solution |
|---|---|---|
| `ErrorPortAllocation` above 0 | Too many connections to the same target at the same time | Add more addresses (up to 8), or spread the servers |
| `IdleTimeoutCount` rises | A connection without traffic is closed after **350 seconds** | Turn on TCP keepalive with less than 350 seconds |
| `PacketsDropCount` above 0 | Lost packets | Look at AWS Health |

```bash
aws cloudwatch get-metric-statistics --namespace AWS/NATGateway --metric-name ErrorPortAllocation \
  --dimensions Name=NatGatewayId,Value=<nat-id> --statistics Sum --period 300 \
  --start-time <start> --end-time <end> --query 'Datapoints[?Sum>`0`]'
```

Each address allows about 55,000 connections to **one** target (address, port and protocol). Set an alarm for `ErrorPortAllocation`.

## Costs

First find out where the traffic goes, with [flow logs](../vpc-flow-logs/index.md). Common reasons:

- **S3 and DynamoDB**: a gateway endpoint is free. This often saves the most.
- **Other AWS services**, such as ECR or CloudWatch Logs: an [interface endpoint](../vpc-endpoints/index.md) can be cheaper with a lot of traffic.
- **Between zones**: use the gateway in the same zone.
- **Test systems**: nobody needs three gateways at night.

## Replace a gateway

Create the new one, change the route with `replace-route`, test, and then delete the old one. Open connections break. The Elastic IP is a different one, unless you move it, so tell partners who use it in their firewall.

## Sources

- [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html)
- [Regional NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html)
- [ErrorPortAllocation](https://repost.aws/knowledge-center/vpc-resolve-port-allocation-errors)

## See also

- [Internet gateway](../internet-gateway/index.md)
- [VPC endpoints](../vpc-endpoints/index.md)
