---
tags:
  - aws
description: "AWS Organizations: create and invite accounts, move them between OUs, delegate administration, close accounts, and protect the management account."
---
# AWS Organizations

<div class="kb-summary">
AWS Organizations puts many accounts under one roof: one bill, common limits and central security. The management account is the most powerful one, so run nothing else in it.

*Applies to: AWS Organizations · AWS CLI v2*
</div>

```d2
direction: down

r: "Root"
m: "Management account\nbilling only"
s: "OU Security" {
  l: "Log archive"
  a: "Security tools"
}
i: "OU Infrastructure" {
  n: "Network"
}
w: "OU Workloads" {
  p: "OU Production"
  t: "OU Test"
}
x: "OU Suspended"

r -> m
r -> s
r -> i
r -> w
r -> x
```

## Look at it

```bash
aws organizations describe-organization --query 'Organization.[Id,MasterAccountId,FeatureSet]'
aws organizations list-accounts --query 'Accounts[].[Id,Name,Email,Status]' --output table
aws organizations list-roots --query 'Roots[].[Id,PolicyTypes]'
aws organizations list-organizational-units-for-parent --parent-id <root-or-ou-id> --output table
```

`FeatureSet` has to be `ALL`. With `CONSOLIDATED_BILLING` only the bill is shared, and policies don't work.

## Create an account

```bash
aws organizations create-account --email aws-shop-prod@example.com --account-name shop-prod
aws organizations describe-create-account-status --create-account-request-id <request-id>
aws organizations move-account --account-id <account-id> --source-parent-id <root-id> --destination-parent-id <ou-id>
```

- Each account needs its **own** email address. Use a mailbox that belongs to a team, not to one person.
- The role `OrganizationAccountAccessRole` is created in it. The management account can use it as an administrator.
- If you use **AWS Control Tower**, create accounts there (Account Factory). It sets up logs and rules directly.

## Invite an existing account

1. Check its contracts, reservations and credits, because the bill moves to the management account.
2. Send the invitation, and accept it in the other account.
3. Create the role `OrganizationAccountAccessRole` there yourself. It doesn't come by itself.
4. Test the [SCPs](../service-control-policies/index.md) before you move the account to its OU.

## Delegate

Don't work in the management account. Give the administration of security services to another account:

```bash
aws organizations list-delegated-administrators --query 'DelegatedAdministrators[].[Id,Name]' --output table
```

GuardDuty, Security Hub, AWS Config, Backup, IAM Identity Center and others can be managed from a member account.

## The management account

- SCPs **don't work** for it. So nothing else should run there.
- Only a few people have access, all with MFA.
- Set an alarm for each login of the root user.

## Close an account

1. Is there data that has to be kept? Are there domains, reservations or Marketplace contracts?
2. Move it to an OU that denies everything, and wait some weeks.
3. `aws organizations close-account --account-id <account-id>`

For 90 days, AWS Support can open it again. Then everything is deleted for good. In 30 days, you can only close a limited part of your accounts.

## Problems

| Message | Cause |
|---|---|
| `EMAIL_ALREADY_EXISTS` | The address is already used for an AWS account |
| `ConstraintViolationException` on creating | Limit of accounts. Ask for more in Service Quotas |
| `ACCOUNT_CANNOT_LEAVE_ORGANIZATION` | Payment data is missing in the account |
| Something fails after a move | Compare the SCPs of the old and the new OU |

## Sources

- [AWS Organizations](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_introduction.html)
- [Quotas](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_reference_limits.html)
- [Close an account](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_close.html)

## See also

- [Account structure](../account-structure/index.md)
- [Service control policies](../service-control-policies/index.md)
