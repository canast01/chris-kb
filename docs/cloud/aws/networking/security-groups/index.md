---
tags:
  - aws
  - networking
description: "AWS security groups: rules that point to other groups, finding open ports to the internet, limits, removing groups, and typical mistakes."
---
# AWS Security Groups

<div class="kb-summary">
A security group is the firewall of a server. It only has rules that allow, and it remembers connections. Use other groups as the source instead of addresses, and the rules stay right when servers change.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

i: "Internet"
lb: "Group sg-lb\nload balancer"
app: "Group sg-app\napplication"
db: "Group sg-db\ndatabase"

i -> lb: "443"
lb -> app: "8080\nsource sg-lb"
app -> db: "5432\nsource sg-app"
```

## Create rules

```bash
aws ec2 create-security-group --group-name sg-app --description "Application" --vpc-id <vpc-id>

aws ec2 authorize-security-group-ingress --group-id <sg-app> \
  --ip-permissions 'IpProtocol=tcp,FromPort=8080,ToPort=8080,UserIdGroupPairs=[{GroupId=<sg-lb>,Description="from load balancer"}]'
```

- Changes work immediately.
- Write in the description **why** the rule exists and who needs it.
- For address lists that you need several times, use a prefix list.
- A new group allows all outgoing traffic. For databases, limit it.

## Open to the whole internet

```bash
aws ec2 describe-security-group-rules \
  --query 'SecurityGroupRules[?IsEgress==`false` && (CidrIpv4==`0.0.0.0/0` || CidrIpv6==`::/0`)].[GroupId,IpProtocol,FromPort,ToPort,Description]' --output table
```

Only 80 and 443 at a load balancer are normal here. Remove SSH (22), RDP (3389) and databases, and use [Session Manager](../../compute/systems-manager/index.md):

```bash
aws ec2 revoke-security-group-ingress --group-id <group-id> --security-group-rule-ids <rule-id>
```

[Security Hub](../../security/security-hub/index.md) and AWS Config can check this all the time.

## A connection doesn't work

1. Which groups does the **target** have? `aws ec2 describe-instances --instance-ids <instance-id> --query 'Reservations[].Instances[].SecurityGroups'`
2. Is there a rule for the right port, protocol and source?
3. Does the **source** allow the outgoing traffic?
4. If the rule names a group as the source: it only works with the **private** address. A connection to the public address comes from the internet.
5. Several groups at one server are added together. There's no rule that forbids something.

A blocked connection gives a timeout. If you see *connection refused*, the security group isn't the reason.

After you remove a rule, existing connections can continue for a while. To cut off an attacker immediately, use a [network ACL](../network-acls/index.md) or isolate the server.

## Remove a group

`DependencyViolation` means that it's still used, by a network interface or by a rule in another group:

```bash
aws ec2 describe-network-interfaces --filters Name=group-id,Values=<group-id> \
  --query 'NetworkInterfaces[].[NetworkInterfaceId,Description,Status]' --output table
aws ec2 describe-security-group-rules --query 'SecurityGroupRules[?ReferencedGroupInfo.GroupId==`<group-id>`].[GroupId,SecurityGroupRuleId]' --output table
```

## Limits

| Limit | At first |
|---|---|
| Incoming rules per group | 60, and 60 outgoing. IPv4 and IPv6 are counted separately |
| Groups per network interface | 5 |
| Both multiplied | At most 1,000 |

A prefix list counts with its **maximum** size, not with the current number of entries.

## Default group

Every VPC has a group with the name `default`. It lets all its members talk to each other. Remove its rules and don't use it.

## Sources

- [Security groups](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- [Quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html)
- [Connection tracking](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-connection-tracking.html)

## See also

- [Network ACLs](../network-acls/index.md)
- [EC2](../../compute/ec2/index.md)
