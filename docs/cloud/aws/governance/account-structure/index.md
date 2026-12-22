---
tags:
  - aws
description: "AWS account structure: why several accounts, a simple plan to start with, names and email addresses, what each new account needs, and typical mistakes."
---
# AWS Account Structure

<div class="kb-summary">
An account is the strongest wall in AWS: for rights, for limits and for costs. Separate at least production, test, logs and backups.

*Applies to: AWS Organizations · AWS Control Tower*
</div>

```d2
direction: right

m: "Management\nbilling"
l: "Log archive\nnobody deletes"
s: "Security\nGuardDuty, Security Hub"
n: "Network\nTransit Gateway, DNS"
b: "Backup\nother administrators"
p: "Shop production"
t: "Shop test"

p -> l: "logs"
t -> l: "logs"
s -> p: "watches"
s -> t: "watches"
p -> n
t -> n
p -> b: "copies"
```

## Why not only one account?

- A mistake in test can't touch production.
- A stolen key only opens one account.
- Many limits count per account. A test can't use them up for production.
- The bill shows immediately who causes which costs.

## Start with these

| Account | What's inside | Who has access |
|---|---|---|
| Management | Organization and bill | Two or three people |
| Log archive | CloudTrail and Config of all accounts | Almost nobody, read only |
| Security | GuardDuty, Security Hub, Inspector | Security team |
| Network | Transit Gateway, VPN, central DNS | Network team |
| Backup | Locked copies | Other people than those of production |
| For each application: production and test | The application | Its team |

A small company can begin with fewer: management, logs with security, production, test. Backups should be separate from the start.

## Rules for the OUs

- Build OUs by **rules**, not by departments. Departments change.
- Keep it flat. Two or three levels are enough.
- Attach policies to OUs, not to single accounts.
- Create an OU for tests of policies, and one for accounts that will be closed.

## Names

| Thing | Pattern | Example |
|---|---|---|
| Account | `<application>-<environment>` | `shop-prod` |
| Email | `aws+<account>@<company>` | `aws+shop-prod@example.com` |

The email must reach a team and has to work for years. Whoever reads it can reset the root password.

## Each new account

1. OU, owner, cost center and email are written down.
2. Root user: MFA, or removed centrally. No keys.
3. Contacts for billing, operations and security are entered.
4. CloudTrail, Config, GuardDuty and Security Hub are on. Best automatically, for the whole organization.
5. Block public access for S3, EBS snapshots and AMIs. Encrypt EBS by default.
6. The default VPC is deleted.
7. The address range comes from the [common plan](../../networking/vpc/index.md#plan-addresses).
8. A [budget](../../cost/budgets/index.md) with an alarm.
9. Access through IAM Identity Center.

**AWS Control Tower** or a pipeline with Terraform should do this. By hand, steps are forgotten.

## Typical mistakes

- Applications in the management account. SCPs don't work there.
- Email addresses of people who have left the company.
- Accounts without an owner. Check the list twice a year.
- Too many accounts without automation.

## Sources

- [Several accounts: whitepaper](https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html)
- [AWS Control Tower](https://docs.aws.amazon.com/controltower/latest/userguide/what-is-control-tower.html)

## See also

- [AWS Organizations](../aws-organizations/index.md)
- [Cross-account access](../../identity/cross-account-access/index.md)
