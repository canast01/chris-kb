---
tags:
  - azure
  - cost
description: "Azure billing: kinds of contracts, roles for the bill, check an invoice in ten minutes, daily export to storage with FOCUS, and payment problems."
---
# Cost Management and Billing

<div class="kb-summary">
This page is about the contract and the bill: which kind of contract, who may see what, invoices, and exporting the data.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: down

ba: "Billing account\n(contract)"
bp: "Billing profile\n(one invoice)"
is: "Invoice section\n(for example a department)"
s: "Subscriptions"

ba -> bp -> is -> s
```

## Which contract do you have?

**Cost Management + Billing** → **Properties** → **Type**.

| Type | Who | Structure |
|---|---|---|
| Microsoft Customer Agreement (MCA) | Most new customers | Account → profile → section → subscription |
| Enterprise Agreement (EA) | Large companies | Account → department → enrollment account → subscription |
| Microsoft Online Services Program | By credit card, older | Account → subscription |
| Cloud Solution Provider (CSP) | Through a partner | The bill comes from the partner |

With commands: `az billing account list --query "[].{name:displayName, type:agreementType}" --output table`.

## Two worlds of rights

Rights for the **bill** and rights for **resources** are separate. An owner of a subscription may not see the invoice, and accounting doesn't see any VMs. That's good.

| Task | Role |
|---|---|
| Accounting: see and download invoices | *Invoice manager* or *Billing profile reader* (MCA), *Enterprise Administrator (read only)* (EA) |
| Create subscriptions | *Azure subscription creator* (MCA), *account owner* (EA) |
| Team sees its own costs | *Cost Management Reader* at the subscription |

At least **two** people need the highest role at the billing account. If the only one leaves the company, it takes weeks with support.

## Check an invoice

1. Total: does it fit the forecast?
2. The three most expensive services: larger than last month? Why?
3. **Marketplace**: products of other companies are often on their own invoice, and discounts don't apply to them.
4. Reservations: anything bought or renewed that you don't know?
5. Subscriptions that nobody knows.

For details: **Invoices** → **Download** → **Azure usage and charges** as CSV.

## Export every day

If you want to work with the data in Power BI or Excel:

1. **Cost Management** → **Exports** → **Create**.
2. As the type, choose **Cost and usage details (FOCUS)**. That's an open format which AWS and Google can deliver too. It contains actual and amortized costs in one file.
3. Daily for the current month, into a storage account.
4. Also create an export of **last month's costs**: that's the final state.

Files have several parts if they're large. Read all of them that are named in `manifest.json`. Protect the storage account: prices and names of projects are in there.

## Payment problems

If a credit card is refused, the subscription goes to *past due* and later *disabled*. Then VMs stop. Data is kept for a limited time. So:

- Enter a group address for invoices.
- Look at the end date of the card. Better: payment by invoice.
- After paying, it can take up to 24 hours until everything works again. You must start the VMs yourself.

## Sources

- [Kinds of accounts](https://learn.microsoft.com/azure/cost-management-billing/manage/view-all-accounts)
- [Roles in MCA](https://learn.microsoft.com/azure/cost-management-billing/manage/understand-mca-roles)
- [Exports](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-improved-exports)
- [Past due](https://learn.microsoft.com/azure/cost-management-billing/manage/resolve-past-due-balance)

## See also

- [Azure Cost Management](../cost-management/index.md)
- [Subscriptions](../../governance/subscriptions/index.md)
