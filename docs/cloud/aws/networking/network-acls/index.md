---
tags:
  - aws
  - networking
description: "AWS network ACLs: when they make sense, why the return ports matter, the order of rules, and how to find a blocked connection."
---
# AWS Network ACLs

<div class="kb-summary">
A network ACL is a firewall at the edge of a subnet. It doesn't remember connections, so answers need their own rule. Leave the default open, and use security groups for the normal rules.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

c: "Client\nport 51000"
i: "Incoming rule\nTCP 443"
s: "Server\nport 443"
o: "Outgoing rule\nTCP 1024-65535"

c -> i: "request"
i -> s
s -> o: "answer"
o -> c
```

## Compared with security groups

| | Network ACL | [Security group](../security-groups/index.md) |
|---|---|---|
| Works for | A whole subnet | Each network interface |
| Remembers connections | **No**. Both directions need a rule | Yes |
| Can deny | Yes | No, only allow |
| Order | Lowest number first. The first match counts | All rules together |
| Source can be a group | No, only addresses | Yes |
| Traffic within the subnet | Not checked | Checked |

## When does it make sense?

- Block a certain address quickly
- An extra fence, for example around a database subnet
- A rule that says so

In other cases, it's only another place for mistakes.

## Look at it

```bash
aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=<subnet-id> \
  --query 'NetworkAcls[].Entries[].[Egress,RuleNumber,RuleAction,Protocol,PortRange.From,PortRange.To,CidrBlock]' --output table
```

`Egress` is `True` for outgoing rules. Protocol `6` is TCP, `17` UDP, `1` ICMP and `-1` everything. The last rule (`32767`) always denies.

A new ACL that you create yourself **denies everything** at first. The default ACL of a VPC allows everything.

## Block an address

```bash
aws ec2 create-network-acl-entry --network-acl-id <acl-id> --ingress --rule-number 50 \
  --protocol -1 --rule-action deny --cidr-block 203.0.113.7/32
```

The number has to be lower than the one of the rule that allows. Behind a load balancer or CloudFront, this doesn't help, because the servers see its address. Use AWS WAF there.

## Example: database subnet

| Direction | Number | Protocol | Port | Source or target | Action |
|---|---|---|---|---|---|
| In | 100 | TCP | 5432 | 10.20.16.0/20 | Allow |
| Out | 100 | TCP | 1024-65535 | 10.20.16.0/20 | Allow |

If the application runs in several subnets, each one needs its own rules. Leave steps of 10 or 100 between the numbers.

## Problems

| What you see | Cause |
|---|---|
| Timeout, although the security group is right | The rule for the return ports 1024-65535 is missing |
| Servers in the subnet can't load updates | Outgoing 443 **and** incoming 1024-65535 are needed |
| A new rule does nothing | A rule with a lower number matches first |
| [Flow logs](../vpc-flow-logs/index.md) show ACCEPT for the request and REJECT for the answer | This is typical of a network ACL |

There's space for 20 rules per direction, and at most 40 after an increase.

## Sources

- [Network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html)
- [Quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html)

## See also

- [Security groups](../security-groups/index.md)
- [VPC Flow Logs](../vpc-flow-logs/index.md)
