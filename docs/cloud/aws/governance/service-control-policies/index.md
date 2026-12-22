---
tags:
  - aws
description: "Service control policies: how they work, tested examples, a safe way to introduce them, limits, and Access Denied because of an SCP."
---
# AWS Service Control Policies

<div class="kb-summary">
An SCP sets the outer limit for whole accounts. It never gives rights. Not even the root user of a member account can pass it. A mistake can stop all systems, so test in one account first.

*Applies to: AWS Organizations · AWS CLI v2*
</div>

```d2
direction: right

r: "Root SCP\nallows"
o: "OU SCP\nallows"
a: "Account SCP\nallows"
i: "IAM policy\nallows"
y: "Allowed"

r -> o -> a -> i -> y
```

Every level has to allow the action. One `Deny` at any level is enough to block it.

## Which kind of policy?

| Policy | Limits |
|---|---|
| **SCP** | What **your** users and roles may do |
| **RCP** | Who may reach your **resources**, also from outside. For certain services, such as S3, KMS, STS, SQS and Secrets Manager |
| **Declarative policy** | Settings of a service, for example no public AMIs. Also works for new functions |

SCPs don't work for the management account, for service-linked roles, and for users from outside.

## Example: protect the log and stay in the Region

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ProtectLog",
      "Effect": "Deny",
      "Action": ["cloudtrail:StopLogging", "cloudtrail:DeleteTrail", "cloudtrail:UpdateTrail",
                 "config:StopConfigurationRecorder", "config:DeleteConfigurationRecorder",
                 "guardduty:DeleteDetector", "guardduty:DisassociateFromAdministratorAccount"],
      "Resource": "*"
    },
    {
      "Sid": "StayInOrganization",
      "Effect": "Deny",
      "Action": "organizations:LeaveOrganization",
      "Resource": "*"
    },
    {
      "Sid": "OnlyOurRegions",
      "Effect": "Deny",
      "NotAction": ["iam:*", "organizations:*", "route53:*", "cloudfront:*", "sts:*", "support:*",
                    "budgets:*", "ce:*", "health:*", "waf:*", "wafv2:*", "globalaccelerator:*", "shield:*"],
      "Resource": "*",
      "Condition": { "StringNotEquals": { "aws:RequestedRegion": ["eu-west-1", "eu-central-1", "us-east-1"] } }
    }
  ]
}
```

Worldwide services run in `us-east-1`. If you leave this Region out, check the list of exceptions very carefully. AWS has a longer example in its documentation.

## Introduce it safely

!!! danger "Never start at the root"
    1. Create a test account in an OU of its own, and attach the SCP there.
    2. Look in CloudTrail at which actions the real accounts used in the last 90 days. Would the SCP block one of them?
    3. Then test accounts, then one production account, then the OU.
    4. Leave the policy `FullAWSAccess` attached. Without it, **everything** is denied.

```bash
aws organizations create-policy --type SERVICE_CONTROL_POLICY --name protect-log \
  --description "Protect logs" --content file://scp.json
aws organizations attach-policy --policy-id <policy-id> --target-id <ou-id>
aws organizations detach-policy --policy-id <policy-id> --target-id <ou-id>      # the way back
```

## Exceptions

Give an emergency role an exception, and protect this role from changes:

```json
"Condition": { "ArnNotLike": { "aws:PrincipalArn": "arn:aws:iam::*:role/emergency-admin" } }
```

## Access Denied because of an SCP

The message contains `with an explicit deny in a service control policy`. Members of the account often can't see the SCP. Look from the management account:

```bash
aws organizations list-policies-for-target --target-id <account-id> --filter SERVICE_CONTROL_POLICY --query 'Policies[].[Id,Name]' --output table
aws organizations list-parents --child-id <account-id>        # then the same for each OU up to the root
aws organizations describe-policy --policy-id <policy-id> --query Policy.Content --output text | jq .
```

## Limits

| Limit | Value |
|---|---|
| SCPs per root, OU or account | 10 |
| Size of an SCP | 10,240 characters |
| Levels of OUs | 5 |

Older articles still say 5 SCPs with 5,120 characters.

## Sources

- [SCPs](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html)
- [Examples](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps_examples.html)
- [Quotas](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_reference_limits.html)

## See also

- [AWS Organizations](../aws-organizations/index.md)
- [IAM policies](../../identity/iam-policies/index.md)
