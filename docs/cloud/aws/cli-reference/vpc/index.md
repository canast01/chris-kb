---
tags:
  - aws
description: "AWS CLI for networks: show a VPC with all its parts, find who uses an address, check routes and firewalls, and test a path."
---
# VPC with the AWS CLI

<div class="kb-summary">
These commands show how a network is built and why a connection fails. All commands for VPCs begin with `aws ec2`.

*Applies to: AWS CLI v2 · Amazon VPC*
</div>

```d2
direction: right

a: "Whose address?\ndescribe-network-interfaces"
r: "Way there?\ndescribe-route-tables"
s: "Allowed?\ndescribe-security-group-rules"
n: "Blocked at the subnet?\ndescribe-network-acls"
p: "Whole path\nReachability Analyzer"

a -> r -> s -> n -> p
```

## Overview of a VPC

```bash
VPC=<vpc-id>
aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC \
  --query 'sort_by(Subnets,&CidrBlock)[].[SubnetId,CidrBlock,AvailabilityZone,AvailableIpAddressCount,Tags[?Key==`Name`]|[0].Value]' --output table
aws ec2 describe-nat-gateways --filter Name=vpc-id,Values=$VPC --query 'NatGateways[].[NatGatewayId,State,SubnetId]' --output table
aws ec2 describe-vpc-endpoints --filters Name=vpc-id,Values=$VPC --query 'VpcEndpoints[].[ServiceName,VpcEndpointType,State]' --output table
```

Note the difference: `describe-nat-gateways` uses `--filter`, and the others `--filters`.

## Who has this address?

```bash
aws ec2 describe-network-interfaces --filters Name=addresses.private-ip-address,Values=10.20.16.10 \
  --query 'NetworkInterfaces[].[NetworkInterfaceId,InterfaceType,Description,Attachment.InstanceId,Groups[].GroupName]'

# Public address
aws ec2 describe-network-interfaces --filters Name=association.public-ip,Values=203.0.113.10 --query 'NetworkInterfaces[].[NetworkInterfaceId,Description]'
```

The description often shows the service, for example a load balancer or RDS.

## Routes and firewalls of a subnet

```bash
aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=<subnet-id> --query 'RouteTables[].Routes'
aws ec2 describe-security-group-rules --filters Name=group-id,Values=<group-id> \
  --query 'SecurityGroupRules[].[IsEgress,IpProtocol,FromPort,ToPort,CidrIpv4||ReferencedGroupInfo.GroupId,Description]' --output table
```

An empty answer for the routes means that the subnet uses the main table: `--filters Name=vpc-id,Values=$VPC Name=association.main,Values=true`.

## Test the whole path

Reachability Analyzer checks routes, security groups and ACLs without sending a packet. Each analysis costs a small amount:

```bash
P=$(aws ec2 create-network-insights-path --source <instance-id> --destination <instance-id-2> \
  --protocol tcp --destination-port 5432 --query NetworkInsightsPath.NetworkInsightsPathId --output text)
A=$(aws ec2 start-network-insights-analysis --network-insights-path-id "$P" --query NetworkInsightsAnalysis.NetworkInsightsAnalysisId --output text)
aws ec2 describe-network-insights-analyses --network-insights-analysis-ids "$A" \
  --query 'NetworkInsightsAnalyses[].[Status,NetworkPathFound,Explanations[].ExplanationCode]'
```

`NetworkPathFound: false` comes with the reason, for example `ENI_SG_RULES_MISMATCH`. It doesn't check the firewall or the program in the server.

## Errors

| Message | Meaning |
|---|---|
| `DependencyViolation` | Something still uses it. Look at the network interfaces |
| `InvalidSubnet.Conflict` | The range overlaps with another subnet |
| `RouteAlreadyExists` | Use `replace-route` |
| `InvalidPermission.Duplicate` | The rule already exists |

## Sources

- [EC2 and VPC commands](https://docs.aws.amazon.com/cli/latest/reference/ec2/)
- [Reachability Analyzer](https://docs.aws.amazon.com/vpc/latest/reachability/what-is-reachability-analyzer.html)

## See also

- [AWS networking](../../networking/index.md)
- [VPC Flow Logs](../../networking/vpc-flow-logs/index.md)
