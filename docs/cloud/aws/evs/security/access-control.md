---
tags:
  - aws
  - security
  - iam
  - vmware
description: "Rights for Amazon EVS: IAM policies for reading and managing, protection of the hosts in EC2, secrets, and roles in vCenter, NSX and SDDC Manager."
---
# Amazon EVS: Access Control

<div class="kb-summary">
IAM decides who can create and delete hosts. VMware decides who can use what runs on them. IAM rights don't give rights in vCenter.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

r: "Reader"
o: "VMware operator"
a: "EVS administrator"
evs: "EVS and EC2"
vc: "vCenter, NSX"
sec: "Secrets"

r -> evs: "read"
o -> evs: "read"
o -> vc: "work"
a -> evs: "add and delete hosts"
a -> sec: "read"
```

## Before you begin

- Use roles with IAM Identity Center, not IAM users.
- AWS has **no** ready-made policy for EVS users. You write your own.
- Test a new policy with the IAM policy simulator, and then with a test role.

## Read only

Enough for monitoring and for most VMware administrators:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "evs:Get*",
        "evs:List*",
        "ec2:DescribeInstances",
        "ec2:DescribeInstanceStatus",
        "ec2:DescribeRouteTables",
        "ec2:DescribeRouteServer*",
        "ec2:DescribeNetworkAcls",
        "ec2:DescribeSubnets"
      ],
      "Resource": "*"
    },
    {
      "Effect": "Deny",
      "Action": "evs:GetDepotUrl",
      "Resource": "*"
    }
  ]
}
```

The deny is there because the address of the depot has an access token in it.

## Create and manage

Creating an environment needs many EC2 rights, because EVS makes servers, subnets and network cards with **your** rights. AWS publishes the complete policy: [Create and manage an Amazon EVS environment](https://docs.aws.amazon.com/evs/latest/userguide/security-iam-id-based-policy-examples.html). Copy that one and set your Region.

Don't use `ec2:*` instead. It lets the role change every server and network in the account.

## Protect the hosts in EC2

A person with normal EC2 rights can stop an EVS host. That destroys its vSAN data. Two ways to prevent it:

**1. A separate AWS account for EVS.** This is the best way. EC2 administrators of other teams have no access.

**2. A deny for everybody.** Give your hosts a tag, for example `Protect` = `evs`, and add a service control policy:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DontTouchEvsHosts",
      "Effect": "Deny",
      "Action": [
        "ec2:StopInstances",
        "ec2:RebootInstances",
        "ec2:TerminateInstances"
      ],
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": {
        "StringEquals": { "ec2:ResourceTag/Protect": "evs" },
        "ArnNotLike": { "aws:PrincipalArn": "arn:aws:iam::*:role/evs-admin" }
      }
    }
  ]
}
```

Replace `evs-admin` with your own role. Service control policies don't limit service-linked roles, so EVS can still work. People who can remove the tag can get around it, so limit `ec2:DeleteTags` as well. Test it on a normal server with the same tag first.

Also limit `evs:DeleteEnvironment` and `evs:DeleteEnvironmentHost` to one role that needs a second person's approval.

## The role of EVS itself

EVS works with the service-linked role `AWSServiceRoleForAmazonEVS`. AWS creates it with the first environment and keeps its rights up to date. You can't change its rights, and you shouldn't delete it.

## Secrets

The secrets of EVS hold the root passwords of the hosts, and with VCF 5.2.x also the passwords of the appliances. With them, a person gets around all roles in vCenter.

- Allow reading only for the EVS administrators.
- Use your own KMS key. Then you can also control access with the key.
- CloudTrail records every read. Set an alert for reads outside a change.
- Only secrets for connectors get the tag `EvsAccess`.

## Roles in VMware

Give rights to **groups** from your directory, not to single people.

| Group | vCenter | NSX | SDDC Manager (5.2.x) |
|---|---|---|---|
| VMware administrators | Administrator | Enterprise Admin | ADMIN |
| Operators | Own role: start, stop, console, snapshots | Auditor | VIEWER |
| Network team | Read-only | Network Admin | VIEWER |
| Security team | Read-only | Security Admin | VIEWER |
| Backup software | Own role from the manufacturer's list | None | None |
| EVS connector | Read-only | None | VIEWER |

## Verify

```bash
# Who can delete hosts? Run it for each important role
aws iam simulate-principal-policy --policy-source-arn <role-arn> \
  --action-names evs:DeleteEnvironmentHost ec2:TerminateInstances \
  --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

The simulation without more details doesn't take the tag of a server into account. Test the tag rule with a real test server.

Every quarter: go through the groups with their owners, and remove people who have left the team.

## Sources

- [Identity-based policy examples](https://docs.aws.amazon.com/evs/latest/userguide/security-iam-id-based-policy-examples.html)
- [Service-linked roles](https://docs.aws.amazon.com/evs/latest/userguide/using-service-linked-roles.html)
- [Manage secrets](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-secret-rotation.html)
- [Effects of service control policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)

## See also

- [AWS access control](../../security/access-control/index.md)
- [Sign-in](authentication.md)
