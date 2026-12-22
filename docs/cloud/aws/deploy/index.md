---
tags:
  - aws
  - deployment
search:
  boost: 1.5
description: "Set up AWS from the beginning: management account, Control Tower or by hand, sign-in, logs, security services, network, and the first application account."
---
# AWS: Set Up a New Organization

<div class="kb-summary">
The order for a new start: secure the root user, create accounts, set up sign-in, turn on logs and security services, and only then build networks and applications. **AWS Control Tower** does a large part of it for you.

*Applies to: AWS Organizations · AWS Control Tower · IAM Identity Center · AWS CLI v2*
</div>

```d2
direction: right

a: "1. Management account\nroot with MFA"
b: "2. Organization\nand accounts"
c: "3. Sign-in\nIdentity Center"
d: "4. Logs"
e: "5. Security\nservices"
f: "6. Rules (SCP)"
g: "7. Network"
h: "8. First application"

a -> b -> c -> d -> e -> f -> g -> h
```

## Before you begin

- **Mail addresses**: each account needs its own. Use a group mailbox, such as `aws+log@example.com`, and not the address of one person.
- **Phone number and payment**: belong to the company.
- **Address ranges**: a plan that doesn't overlap with your data center. See [Plan addresses](../networking/vpc/index.md#plan-addresses).
- **Regions**: decide which one or two you'll use.
- **Names and tags**: [design standards](../architecture/design-standards/index.md).

## Control Tower or by hand?

| | Control Tower | By hand, with Terraform |
|---|---|---|
| Accounts for logs and security | Created for you | You build them |
| CloudTrail and Config for all | Included | You set them up |
| New accounts | From a form or Terraform | Your own module |
| Freedom | Its rules can't be changed freely | Everything is possible |

For a new organization, take Control Tower. The steps below show what has to be there in the end, whichever way you choose.

## 1. Management account

1. Turn on MFA for the root user, with two devices in different places.
2. Delete access keys of the root user, if there are any.
3. Enter other contacts for billing, operations and **security**. AWS writes to them in an emergency.
4. Set a [budget](../cost/budgets/index.md), so that a mistake is noticed early.

No systems run in this account, now or later.

## 2. Organization and accounts

```bash
aws organizations create-organization --feature-set ALL
ROOT=$(aws organizations list-roots --query 'Roots[0].Id' --output text)
aws organizations create-organizational-unit --parent-id "$ROOT" --name Security

aws organizations create-account --email aws+log@example.com --account-name log-archive --query CreateAccountStatus.Id --output text
aws organizations describe-create-account-status --create-account-request-id <id> --query 'CreateAccountStatus.[State,AccountId,FailureReason]'
```

| Unit (OU) | Accounts |
|---|---|
| Security | log-archive, security, backup |
| Infrastructure | network, shared services |
| Workloads | for each application one for production and one for tests |
| Sandbox | for trying things out, with a small budget |

An account can't simply be deleted. It stays closed for 90 days. See [Account structure](../governance/account-structure/index.md).

## 3. Sign-in

1. Turn on **IAM Identity Center** in the management account, in your main Region. Changing the Region later is a lot of work.
2. Connect your directory (SAML and SCIM), and require MFA.
3. Create permission sets, for example Administrator, Operator and ReadOnly.
4. Give the management of it to another account (*delegated administrator*).
5. Set up the [emergency access](../security/authentication/index.md#emergency-access), and test it.

## 4. Logs

- One [trail for the whole organization](../monitoring/cloudtrail/index.md#set-up-a-trail), for all Regions, into a bucket in the log account
- [AWS Config](../governance/aws-config/index.md) in all accounts, with a central view
- Nobody can delete the logs: Object Lock on the bucket, and a rule (SCP)

## 5. Security services

Make the security account the *delegated administrator*, and turn on *auto-enable* for new accounts:

- [GuardDuty](../security/guardduty/index.md#turn-it-on)
- [Security Hub](../security/security-hub/index.md#turn-it-on)
- [Inspector](../security/inspector/index.md)
- [IAM Access Analyzer](../identity/permission-review/index.md)

Set the [defaults for each account](../security/hardening/index.md#turn-on), such as encryption and the block for public access.

## 6. Rules for all accounts

Begin with few [SCPs](../governance/service-control-policies/index.md), and test each one on the Sandbox first:

- Nobody turns off CloudTrail, Config or GuardDuty
- Nobody leaves the organization
- Only approved Regions

## 7. Network

1. In the network account: address plan with IPAM, Transit Gateway, and VPN or Direct Connect.
2. In each application account: a [VPC](../networking/vpc/index.md) with private subnets in at least two zones.
3. [Endpoints](../networking/vpc-endpoints/index.md) for S3, and for Systems Manager if there's no internet access.
4. DNS between AWS and your data center with Route 53 Resolver.

## 8. First application

Start with something that isn't important. It shows whether sign-in, network, logs, backup and costs work before a critical system moves.

## Verify

```bash
aws organizations list-accounts --query 'Accounts[].[Name,Id,State]' --output table
aws organizations list-aws-service-access-for-organization --query 'EnabledServicePrincipals[].ServicePrincipal'
aws cloudtrail describe-trails --query 'trailList[].[Name,IsOrganizationTrail,IsMultiRegionTrail,S3BucketName]' --output table
```

- [ ] A person from a group can sign in, and only sees their accounts
- [ ] Logs of a member account arrive in the log account
- [ ] A test finding of GuardDuty reaches the right people
- [ ] An action that an SCP forbids is really refused
- [ ] A backup was restored
- [ ] Emergency access works

## Sources

- [Organize your accounts](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html)
- [Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html)
- [Security reference architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html)

## See also

- [Organizations](../governance/aws-organizations/index.md)
- [How it works](../architecture/how-it-works/index.md)
