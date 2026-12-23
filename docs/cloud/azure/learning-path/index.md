---
tags:
  - azure
description: "Learn Azure in five steps: read, build, break and repair in a test subscription with a budget, with a check after each step."
---
# Azure — Learning Path

<div class="kb-summary">
A path in five steps for people who know servers and networks but are new to Azure. After each step, you can do something real.

*Applies to: Azure*
</div>

```d2
direction: right

a: "1. Understand"
b: "2. Build"
c: "3. Operate"
d: "4. Protect"
e: "5. Repair"

a -> b -> c -> d -> e
```

## Before you begin

- A **test subscription** of your own, with a [budget](../cost/budgets/index.md) of a few dollars a month.
- Azure CLI on your computer, or the **Cloud Shell** in the portal.
- Put everything in one resource group, and remove it in the evening. Then it costs almost nothing.

## 1. Understand

- [How It Works](../architecture/how-it-works/index.md)
- [Management Groups](../governance/management-groups/index.md) and [Subscriptions](../governance/subscriptions/index.md)
- [Azure RBAC](../identity/rbac/index.md)

**You can explain:** Why does a *Contributor* get an error when opening a file in storage? What's the difference between `AuthorizationFailed` and `RequestDisallowedByPolicy`?

## 2. Build

- [Virtual Network](../networking/virtual-network/index.md) and [Network Security Groups](../networking/network-security-groups/index.md)
- [Virtual Machines](../compute/virtual-machines/index.md)
- [Storage Accounts](../storage/storage-accounts/index.md)

**Exercise:** A network with two subnets, a Linux VM without a public address, access through Bastion. Then remove it and build the same again with Bicep.

## 3. Operate

- [Health Checks](../operations/health-checks/index.md)
- [Log Analytics](../monitoring/log-analytics/index.md) and [Alerts](../monitoring/alerts/index.md)
- [Azure Backup](../backup-dr/azure-backup/index.md)

**Exercise:** Back up the VM, delete a file and get it back. Make an alert that sends you a mail when the VM is off, and test it.

## 4. Protect

- [Security](../security/index.md): the ten steps
- [Managed Identities](../identity/managed-identities/index.md) and [Key Vault](../security/key-vault/index.md)
- [Private Link](../security/private-link/index.md)

**Exercise:** The VM reads a secret from Key Vault without a password. Then close public access to the vault, and make it work again with a private endpoint.

## 5. Repair

- [Common Issues](../troubleshooting/common-issues/index.md)
- [Diagnostics](../troubleshooting/diagnostics/index.md)
- [Network Watcher](../networking/network-watcher/index.md)

**Exercise:** Let a colleague break something: a security rule, a route, a missing role. Find it with commands, without clicking around.

## Then every week

Half an hour for [Release Notes](../release-notes.md) and Service Health. Azure changes faster than any book.

## Sources

- [Free courses from Microsoft](https://learn.microsoft.com/training/azure/)
- [Free account](https://azure.microsoft.com/free/)

## See also

- [Azure](../index.md)
