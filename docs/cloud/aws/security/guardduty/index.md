---
tags:
  - aws
  - security
description: "Amazon GuardDuty: turn it on for all accounts, understand findings, react to a stolen key or a server that was taken over, and reduce noise."
---
# AWS GuardDuty

<div class="kb-summary">
GuardDuty watches logs and reports attacks, such as stolen keys or servers that mine cryptocurrency. It doesn't block anything. A finding only helps if somebody gets the message and knows what to do.

*Applies to: Amazon GuardDuty · AWS CLI v2*
</div>

```d2
direction: right

c: "CloudTrail"
v: "Network traffic\nand DNS"
o: "Optional: S3, EKS, RDS,\nLambda, malware, runtime"
g: "GuardDuty"
f: "Finding\nwith severity"
e: "EventBridge"
t: "On-call team"

c -> g
v -> g
o -> g
g -> f -> e -> t
```

## Before you begin

- Choose an account for security that manages GuardDuty for the whole organization.
- You don't have to turn on flow logs or CloudTrail for it. GuardDuty reads its own copy.

## Turn it on

In the management account, name the security account as the *delegated administrator*, in **each** Region. Then turn on *auto-enable* for all accounts there.

```bash
aws guardduty list-detectors
aws guardduty get-detector --detector-id <detector-id> --query '[Status,Features[].[Name,Status]]'
```

Also turn it on in Regions that you don't use. Attackers like them.

**Extended Threat Detection** is part of it and costs nothing extra. It connects several small signs to one attack. The more protection plans are on, the more it sees. S3 Protection and Runtime Monitoring are the most useful ones at the start.

## Severity

| Level | Value | Reaction |
|---|---|---|
| Critical | 9.0 and higher | Immediately, also at night |
| High | 7.0 to 8.9 | Immediately |
| Medium | 4.0 to 6.9 | On the same day |
| Low | Below 4.0 | Weekly review |

```bash
aws guardduty list-findings --detector-id <detector-id> \
  --finding-criteria '{"Criterion":{"severity":{"Gte":7},"service.archived":{"Eq":["false"]}}}' --query FindingIds --output text
aws guardduty get-findings --detector-id <detector-id> --finding-ids <finding-id> \
  --query 'Findings[].[Severity,Type,Title,Resource.ResourceType,Service.EventLastSeen]' --output table
```

Create a rule for messages with [EventBridge](../../monitoring/eventbridge/index.md#other-useful-patterns).

## Read the type

`UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS` means: unwanted access, by an identity, with keys of a server that are used outside AWS.

| Begins with | Usually means |
|---|---|
| `CryptoCurrency:EC2` | A server mines coins |
| `Backdoor:EC2` | A server talks to an attacker or attacks others |
| `UnauthorizedAccess:IAMUser` | A key or role was stolen |
| `Recon:` | Somebody looks around |
| `Stealth:IAMUser` | Somebody turned off a log |
| `AttackSequence:` | Several steps that belong together. Critical |

## A server was taken over

1. **Don't stop or delete it.** The memory contains evidence.
2. Create a security group without any rule, also without the outgoing one, and make it the only group of the server.
3. Existing connections can stay open. Block the attacker's address with a [network ACL](../../networking/network-acls/index.md) too.
4. Take it out of the load balancer and the Auto Scaling group, otherwise it's deleted there.
5. Create snapshots of all volumes, and copy them to the security account.
6. Block the role of the server: *Revoke active sessions* in IAM.
7. Build a **new** server from a clean image. Don't repair the old one.
8. Find the way in, and close it. Change all passwords that were on the server.

For stolen keys, see [Access keys](../../identity/access-keys/index.md#a-key-was-published).

## Too many findings

- Find the reason first. A port open to the internet causes many `Recon` findings. Close it.
- For known things, such as your own security scanner, create a *suppression rule* that's as **narrow** as possible, with the finding type **and** the address.
- Never suppress a whole type. Suppressed findings are also missing for the detection of longer attacks.

Findings are kept for 90 days. Export them to S3 for longer.

## Test it

```bash
aws guardduty create-sample-findings --detector-id <detector-id> --finding-types Backdoor:EC2/DenialOfService.Tcp
```

Did the message reach the right people? Tell them before that it's a test.

## Sources

- [Severity](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-severity.html)
- [Server taken over](https://docs.aws.amazon.com/guardduty/latest/ug/compromised-ec2.html)
- [Extended Threat Detection](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-extended-threat-detection.html)

## See also

- [Security Hub](../security-hub/index.md)
- [CloudTrail](../../monitoring/cloudtrail/index.md)
