---
tags:
  - azure
  - deploy
  - landing-zone
description: "Set up Azure from scratch in nine steps: emergency accounts, management groups, subscriptions, policies, logs, hub network, security and budgets, with commands and a final check."
---
# Azure — Subscription and Landing Zone Setup

<div class="kb-summary">
A *landing zone* is the prepared ground: order, rules, network, logs and access exist before the first application arrives.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

i: "1. Access"
m: "2. Groups"
s: "3. Subscriptions"
p: "4. Rules"
l: "5. Logs"
n: "6. Network"
d: "7. Protection"
b: "8. Budget"
t: "9. Test"

i -> m -> s -> p -> l -> n -> d -> b -> t
```

## Before you begin

- An account with **Global Administrator** in Entra ID and a contract with Microsoft (invoice account).
- Agreed: names, address plan, regions, who pays. See [Design Standards](../architecture/design-standards/index.md).
- Time: one to two days for a small company. Decisions take longer than commands.

**Larger company?** Microsoft has a ready-made [accelerator](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/implementation-options) for Bicep, Terraform or the portal. The steps here show what it does, and are enough for a small environment.

## 1. Secure access

1. Two **emergency accounts** with FIDO2 keys, kept in a safe: [Authentication](../security/authentication/index.md#emergency-accounts).
2. Second factor for everybody with [Conditional Access](../identity/conditional-access/index.md). Block old sign-in methods. First *Report-only*, then on.
3. Administrators get their role only when they need it: [PIM](../identity/privileged-identity-management/index.md).

## 2. Management groups

```bash
az account management-group create --name mg-company --display-name "Company"
az account management-group create --name mg-platform --display-name "Platform" --parent mg-company
az account management-group create --name mg-workloads --display-name "Workloads" --parent mg-company
az account management-group create --name mg-prod --display-name "Production" --parent mg-workloads
az account management-group create --name mg-test --display-name "Test" --parent mg-workloads
az account management-group create --name mg-sandbox --display-name "Sandbox" --parent mg-company
```

- Three levels are enough. Don't copy your organization chart, because it changes every year.
- Never set policies at the *root management group*. They apply to everything, also to emergency repairs.
- `AuthorizationFailed`? A Global Administrator has no rights in Azure at first. Switch on **Entra ID** → **Properties** → **Access management for Azure resources**, and off again afterwards.

## 3. Subscriptions

For the start: one for the platform (network, logs), one for production, one for tests. Then move them:

```bash
az account management-group subscription add --name mg-platform --subscription <subscription-id>
```

Rights and policies of the old place end, those of the new one apply at once. See [Subscriptions](../governance/subscriptions/index.md).

## 4. Rules

Begin with only four. All of them exist already in Azure:

| Policy | Effect |
|---|---|
| Allowed locations | Forbid |
| Require a tag on resource groups | Forbid |
| Microsoft cloud security benchmark | Only report |
| Not allowed resource types | Forbid, for example expensive ones in the sandbox |

```bash
az policy assignment create --name allowed-locations --display-name "Allowed locations" \
  --scope /providers/Microsoft.Management/managementGroups/mg-company \
  --policy e56962a6-4747-49cd-b67b-bf8b01975c4c \
  --params '{"listOfAllowedLocations": {"value": ["westeurope", "northeurope"]}}' \
  --enforcement-mode DoNotEnforce
```

`DoNotEnforce` only reports. After a week without surprises: the same command with `--enforcement-mode Default`. See [Azure Policy](../governance/azure-policy/index.md).

## 5. Logs

```bash
az group create --name rg-logs-prod --location westeurope
az monitor log-analytics workspace create --resource-group rg-logs-prod --workspace-name log-platform-prod --location westeurope --retention-time 90
```

Send the activity log of **each** subscription there, and the sign-in logs of Entra ID: [Diagnostic Settings](../monitoring/diagnostic-settings/index.md).

## 6. Network

```bash
az group create --name rg-hub-prod --location westeurope
az network vnet create --resource-group rg-hub-prod --name vnet-hub-prod --location westeurope --address-prefixes 10.0.0.0/22 \
  --subnet-name GatewaySubnet --subnet-prefixes 10.0.0.0/27
az network vnet subnet create --resource-group rg-hub-prod --vnet-name vnet-hub-prod --name AzureFirewallSubnet --address-prefixes 10.0.0.64/26
az network vnet subnet create --resource-group rg-hub-prod --vnet-name vnet-hub-prod --name AzureBastionSubnet --address-prefixes 10.0.0.128/26
```

- Then the connection to the office ([VPN](../networking/vpn-gateway/index.md)), the way out (NAT gateway or firewall, see [Virtual Network](../networking/virtual-network/index.md)) and peering to each spoke.
- A firewall costs money every hour, even without traffic. A small company often doesn't need one at first.

## 7. Protection

- [Defender for Cloud](../security/defender-for-cloud/index.md): the free part everywhere, paid plans at least for production servers.
- A contact for security messages: **Defender for Cloud** → **Environment settings** → **Email notifications**.
- A vault for backup, with immutability and soft delete: [Azure Backup](../backup-dr/azure-backup/index.md).

## 8. Budget

One [budget](../cost/budgets/index.md) for each subscription, with messages at 50, 80 and 100 %. Tags for cost center and owner from the first day.

## Verify

```bash
az account management-group show --name mg-company --expand --recurse --query "{name:displayName, children:children[].displayName}" --output json
az policy assignment list --scope /providers/Microsoft.Management/managementGroups/mg-company --query "[].{name:displayName, mode:enforcementMode}" --output table
az network vnet subnet list --resource-group rg-hub-prod --vnet-name vnet-hub-prod --query "[].{name:name, range:addressPrefix}" --output table
```

Then try what must **not** work:

- Create a resource group in a forbidden region. Expected: `RequestDisallowedByPolicy` (once enforcement is on).
- Sign in without a second factor. Expected: blocked.
- Sign in with an emergency account. Expected: it works, **and an alert arrives**.
- Build a test VM without a public address, and reach it through Bastion. Then remove it.

## Sources

- [Landing zones](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/)
- [Management groups](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups)
- [Access for Global Administrators](https://learn.microsoft.com/azure/role-based-access-control/elevate-access-global-admin)

## See also

- [Azure Governance](../governance/index.md)
- [Azure Architecture — Design Standards](../architecture/design-standards/index.md)
