---
tags:
  - azure
  - operations
description: "Azure questions and answers: stopped VMs that still cost money, roles, regions and zones, public addresses, backup, encryption, cost and support."
---
# Microsoft Azure — Frequently Asked Questions

<div class="kb-summary">
Short answers to the questions that come up most often, with a link to the full page.

*Applies to: Azure*
</div>

```d2
direction: right

q: "Question"
a: "Short answer"
p: "Page with\ncommands"

q -> a -> p
```

## Servers

### Why does a VM cost money although it's off?

It was shut down in the operating system, so its state is *Stopped*. Only **Stopped (deallocated)** ends the computing costs. Disks and fixed addresses always cost money. [Procedures](procedures/index.md)

### Why does my VM no longer start?

`AllocationFailed` means that Azure has no space for this size at the moment. Try another size or zone. [Common Issues](../troubleshooting/common-issues/index.md)

### Do I need an availability set or zones?

Zones for everything new. They protect against the failure of a whole building. [Availability Zones](../compute/availability-zones/index.md)

## Network

### Why does a new VM have no internet?

New networks have private subnets. Set up a NAT gateway or go through a firewall. [Virtual Network](../networking/virtual-network/index.md)

### Which rule wins, the one at the subnet or at the network card?

None. Incoming traffic must be allowed by **both**: first subnet, then card. For outgoing it's the other way round. [Network Security Groups](../networking/network-security-groups/index.md)

### Can two spokes talk to each other?

Not by themselves. Peering isn't passed on. The way goes through a firewall in the hub, or you connect them directly. [How It Works](../architecture/how-it-works/index.md#the-usual-network)

## Rights

### I'm Owner. Why can't I open a file in storage?

Owner is for managing. For the data you need *Storage Blob Data Reader* or *Contributor*. [Azure RBAC](../identity/rbac/index.md)

### Why does a new role not work yet?

It can take up to 10 minutes. Sign out and in again. For managed identities it can take hours, because their token is kept for up to 24 hours.

### Is Global Administrator the same as Owner?

No. One is for Entra ID, the other for Azure. A Global Administrator can give themself access to Azure, and that's visible in the log.

## Data

### Does Azure back up my VMs automatically?

**No.** You have to set it up, for each VM or with a policy. SQL Database does have automatic backups. [Azure Backup](../backup-dr/azure-backup/index.md)

### Is a second copy (GRS) a backup?

No. If you delete a file, it's deleted in the copy too. [Storage Accounts](../storage/storage-accounts/index.md)

### Is my data encrypted?

On the disk always, with keys from Microsoft. Your own keys only make sense if a rule demands it. [Encryption](../security/encryption/index.md)

## Money and help

### Does a budget stop the costs?

No. It only sends a message. [Budgets](../cost/budgets/index.md)

### How quickly does support answer?

It depends on the plan. In the most serious case, with *Standard* within one hour. *Developer* has no such cases. [Escalation](../troubleshooting/escalation/index.md)

## Sources

- [Azure documentation](https://learn.microsoft.com/azure/)
- [Security groups: order](https://learn.microsoft.com/azure/virtual-network/network-security-group-how-it-works)

## See also

- [Azure — Common Issues](../troubleshooting/common-issues/index.md)
- [Azure — How It Works](../architecture/how-it-works/index.md)
