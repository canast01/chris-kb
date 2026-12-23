---
tags:
  - azure
  - architecture
description: "Azure design standards: names, address ranges, environments, availability by importance, building with code, and a checklist for each new application."
---
# Azure Architecture — Design Standards

<div class="kb-summary">
Agree on these standards before the first project. Later, each team has its own way and nothing fits together.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

d: "Design"
c: "Checklist"
b: "Bicep or Terraform"
t: "Test"
p: "Production"

d -> c -> b -> t -> p
```

## Names

Type, application, environment, region, number: `vm-shop-prod-weu-01`.

| Resource | Example | Special |
|---|---|---|
| Resource group | `rg-shop-prod-weu` | |
| Virtual network | `vnet-shop-prod-weu` | |
| VM | `vm-shop-prod-weu-01` | Computer name on Windows: at most 15 characters |
| Storage account | `stshopprodweu01` | Only small letters and digits, 3 to 24, unique worldwide |
| Key Vault | `kv-shop-prod-weu` | 3 to 24, unique worldwide |

Tags: [Tagging Standards](../../governance/tagging-standards/index.md).

## Addresses

- One plan for **everything**: offices, Azure, AWS, partners. No overlap, ever.
- For example one `/16` for each region, and from it one `/22` or `/24` for each application.
- Azure takes 5 addresses from each subnet.
- Special subnets: `GatewaySubnet` at least `/27`, `AzureBastionSubnet` at least `/26`, `AzureFirewallSubnet` `/26`, Application Gateway `/24`.
- Leave space. A subnet can be made larger only if the addresses next to it are free.

## How important is it?

Ask for each application: how long may it stand still (RTO), how much data may be lost (RPO)?

| Class | Stand still | Data loss | Build |
|---|---|---|---|
| Critical | Minutes | Almost none | Several zones, second region ready |
| Important | Hours | 15 minutes | Two zones, [Site Recovery](../../backup-dr/azure-site-recovery/index.md) |
| Normal | One day | One day | One zone, daily backup |
| Test | Days | All | Build new from code |

Each class up costs about twice as much. So let the department decide, not only IT.

## Rules for building

1. **Production only from code** (Bicep or Terraform) in Git, checked by a second person. In the portal, only look.
2. First `what-if` or `plan`, then apply.
3. Test and production are built from the same code with other values.
4. No secrets in code, but in [Key Vault](../../security/key-vault/index.md).
5. A lock on what must never disappear: networks, vaults, databases.

```bash
az lock create --name no-delete --resource-group <rg> --lock-type CanNotDelete --notes "Owner: team network"
```

A lock doesn't protect the data in it: rows in a database and files in storage can still be deleted. For that you need backup and [soft delete](../../storage/blob-storage/index.md).

## Checklist for each new application

- Owner and tags are filled in
- RTO and RPO are agreed in writing
- Address range comes from the plan
- No public address, except at gateway or firewall
- Sign-in with managed identities
- Backup runs, and a **restore was tested**
- Logs and at least three alerts
- Budget
- Who's called at night?
- How is it removed again?

## Sources

- [Rules for names](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules)
- [Abbreviations](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations)
- [Plan addresses](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/plan-for-ip-addressing)
- [Reliability](https://learn.microsoft.com/azure/well-architected/reliability/)

## See also

- [Azure — How It Works](../how-it-works/index.md)
- [Azure Governance](../../governance/index.md)
