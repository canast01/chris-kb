---
tags:
  - aws
description: "AWS billing: when the bill is ready, who may see it, how discounts are shared between accounts, payment problems, and mistakes on the bill."
---
# AWS Billing

<div class="kb-summary">
The bill for a month is final some days after the month ends. In an organization, the management account pays for all. This page is about bills and access. For the reasons of costs, see Cost Explorer.

*Applies to: AWS Billing and Cost Management · AWS Organizations*
</div>

```d2
direction: right

a: "Account shop-prod"
b: "Account shop-test"
c: "Account network"
m: "Management account\none bill"
p: "Payment"
e: "Data Exports\ndetails in S3"

a -> m
b -> m
c -> m
m -> p
m -> e
```

## Who may see costs?

IAM users and roles can't see the billing pages at first, not even administrators:

1. Sign in as the **root user** of the account.
2. Open **Account**, and activate *IAM user and role access to Billing information*.
3. Give the role a policy, for example `AWSBillingReadOnlyAccess`.

The management account decides whether member accounts see their own costs (*Cost Management preferences*).

## Where do I find …?

| Question | Page |
|---|---|
| The bill as a PDF | **Bills** or **Invoices** |
| What did each account cost? | **Bills > Charges by account** |
| Address, tax number | **Tax settings** |
| Payment method, open bills | **Payments** |
| Credits, and until when | **Credits** |
| Free limits | **Free tier** |

## Shared discounts

Savings Plans and Reserved Instances of one account also help the other accounts, if something is left over. Volume prices count for all accounts together. In *Billing preferences*, you can turn off sharing for single accounts.

This can surprise a team: its costs change although it did nothing, because another team uses the discount now.

## Typical questions

| Question | Answer |
|---|---|
| I deleted everything, and still pay | Snapshots, public addresses, logs, KMS keys, NAT gateways, or things in **another Region**. Cost Explorer, grouped by Region, shows it |
| A stopped server costs money | Its disks and its public address do |
| The bill is different from Cost Explorer | Taxes, rounding, credits, or the month isn't final yet |
| A Marketplace product appears | It has its own contract. End it under **AWS Marketplace > Manage subscriptions** |
| An unknown Region or service | Check whether [an access key was stolen](../../identity/access-keys/index.md#a-key-was-published) |

If you think that a charge is wrong, open a case with the type **Account and billing**. This is free in every support plan.

## Payment failed

Accounts with open bills can be suspended. The emails go to the address of the management account and to the **billing contact**. Enter a team address there, and check the end date of the credit card.

## Sources

- [Billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/billing-what-is.html)
- [Access to billing](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/control-access-billing.html)
- [One bill for all accounts](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/consolidated-billing.html)

## See also

- [Cost Explorer](../cost-explorer/index.md)
- [AWS Organizations](../../governance/aws-organizations/index.md)
