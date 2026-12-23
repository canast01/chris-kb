---
tags:
  - azure
  - governance
description: "Azure subscriptions: when you need another one, checklist for a new one, limits and quotas, moving resources, and what happens after you cancel one."
---
# Subscriptions

<div class="kb-summary">
A subscription is a border: for the bill, for rights and for limits. It costs nothing to have several.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

b: "Billing account"
s1: "Production"
s2: "Test"
s3: "Platform"
e: "Entra ID\n(sign-in)"

b -> s1
b -> s2
b -> s3
s1 -> e
s2 -> e
s3 -> e
```

## When do you need another one?

| Reason | Own subscription? |
|---|---|
| Production and test | **Yes** |
| Shared network, logs, sign-in | Yes, "platform" |
| Large application with its own team | Yes |
| Limits are nearly reached | Yes |
| Each small project | No, a resource group is enough |

## Checklist for a new one

1. Put it in the right [management group](../management-groups/index.md).
2. Name with a purpose: `sub-shop-prod`.
3. Give rights to groups. Two or three owners, through PIM.
4. [Budget](../../cost/budgets/index.md) with a mail to the team.
5. Send the [activity log](../../monitoring/activity-log/index.md) to the workspace.
6. Alert for [Service Health](../../monitoring/service-health/index.md).
7. Defender for Cloud: which plans?
8. Connect the network with the hub, with an address range that nobody else uses.

Do it with Bicep or Terraform. By hand, a step is missing each time.

## Look and change

```bash
az account list --all --query "[].{name:name, id:id, state:state, tenant:tenantId}" --output table
az account set --subscription <subscription-id>
az account show --query name --output tsv
```

!!! tip "The wrong subscription"
    Many accidents happen because a command ran in the wrong one. In scripts, always give `--subscription`.

## Limits

Some limits are fixed, for example 980 resource groups for each subscription. Others are **quotas** that you can raise, for example CPUs for each region:

```bash
az vm list-usage --location <region> --query "[?currentValue!='0'].{what:localName, used:currentValue, limit:limit}" --output table
```

Request more under **Quotas** in the portal. Do it **before** a project and before an emergency: in the region for recovery, the quota is often still at the standard value.

A quota isn't a promise that there's hardware. For that there are *capacity reservations*.

## Switch on services

```bash
az provider list --query "[?registrationState=='Registered'].namespace" --output tsv
az provider register --namespace Microsoft.RecoveryServices
```

`MissingSubscriptionRegistration` means that exactly this is missing.

## Move resources

Many resources can move to another subscription, but not all, and often only together with everything that belongs to them. The resource gets a **new ID**: rights directly on it, alerts and scripts have to be adjusted. Test first:

```bash
az resource invoke-action --action validateMoveResources --ids /subscriptions/<subscription-id>/resourceGroups/<rg> \
  --request-body '{"resources":["<resource-id>"],"targetResourceGroup":"/subscriptions/<target-id>/resourceGroups/<target-rg>"}'
```

No answer means that it's possible.

## Change the tenant

If you move a subscription to another Entra tenant, **all role assignments are deleted** and managed identities stop working. Key Vaults need the new tenant. That's a project, not a click.

## Cancel

After canceling, everything stops at once. Data is kept for 30 to 90 days and then deleted for good. Before that:

1. Is there anything still in it? Backups too?
2. Reservations and savings plans don't end with it.
3. First take rights away and wait two weeks. If nobody calls, cancel.

## Sources

- [Plan subscriptions](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-subscriptions)
- [All limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits)
- [Move resources](https://learn.microsoft.com/azure/azure-resource-manager/management/move-resource-group-and-subscription)
- [Cancel](https://learn.microsoft.com/azure/cost-management-billing/manage/cancel-azure-subscription)

## See also

- [Management Groups](../management-groups/index.md)
- [Azure Cost](../../cost/index.md)
