---
tags:
  - azure
  - certifications
description: "Azure certification review plan: eight weeks to AZ-104 Administrator, with free material, practice assessments and a safe lab."
---
# Azure Certification Review Plan

<div class="kb-summary">
Eight weeks to AZ-104, with free material and a safe place to practise.

*Applies to: Azure certifications, checked on 2026-12-31*
</div>

## The order

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "AZ-900\n(you can skip it)"
b: "AZ-104\nAdministrator"
c: "AZ-305 Architect\nneeds AZ-104"
d: "AZ-700 Networks or\nSC-500 Security"
a -> b
b -> c
b -> d
```

## Eight weeks to AZ-104

| Week | Learn | You can do |
|---|---|---|
| 1 | Entra ID, roles, management groups | Give a group one role on one resource group |
| 2 | Policy, locks, tags, costs | Block a region with a policy |
| 3 | Storage accounts, Blob, Files, SAS | Share one file for one hour |
| 4 | VMs, scale sets, App Service, containers | Build a VM from a Bicep file |
| 5 | VNets, NSGs, routes, DNS | Send traffic through a firewall |
| 6 | Peering, VPN, load balancers, private endpoints | Reach a storage account without a public address |
| 7 | Azure Monitor, backup | Get an alert, restore a VM |
| 8 | Practice assessments | Explain every wrong answer |

The weeks are a suggestion. Take more time where you have no experience.

## Material

| What | Cost |
|---|---|
| Microsoft Learn courses and study guides | Free |
| Practice assessments from Microsoft | Free, as often as you like |
| Exam sandbox: try the buttons of the exam | Free |
| Azure free account | 200 USD credit for 30 days, and some services free for 12 months |

**The free sandboxes inside Microsoft Learn courses are gone.** Use your own test subscription.

## Keep the lab cheap

- Put everything in one resource group and delete it the same day.
- Set a budget with an alert. **A budget doesn't stop spending,** it only sends a message.
- Don't leave a firewall, VPN gateway or Bastion running. They cost money every hour.

Sources: [practice assessments](https://learn.microsoft.com/en-us/credentials/certifications/practice-assessments-for-microsoft-certifications), [AZ-104 study guide](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/az-104), [free account](https://azure.microsoft.com/en-us/pricing/purchase-options/azure-account), [budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets).
