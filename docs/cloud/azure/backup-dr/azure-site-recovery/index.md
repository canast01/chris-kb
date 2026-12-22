---
tags:
  - azure
  - disaster-recovery
description: "Azure Site Recovery for Azure VMs: how it works, what it can't do, prepare the second region, turn on replication, make a recovery plan, and test it."
---
# Azure Site Recovery

<div class="kb-summary">
Site Recovery copies your VMs all the time to a second region or zone. If the first one fails, you start the copies there.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Region 1" {
  vm: "VM"
  c: "Cache storage"
}
b: "Region 2" {
  d: "Copies of the disks"
  n: "VM is created\nonly at failover"
}

a.vm -> a.c: "changes"
a.c -> b.d: "all the time"
b.d -> b.n
```

## How it works

- A small program in the VM (Mobility service) sends every change to a storage account, and from there to disks in the second region.
- Every five minutes there's a new recovery point. It's like a server whose plug was pulled.
- If you want, there are also points where the applications are consistent.
- In the second region, you pay for **disks**, not for servers. The servers start only at a [failover](../failover/index.md).

## What it isn't

- **Not a backup.** Points go back 15 days at most, and damaged data is copied too. You need [backup](../azure-backup/index.md) as well.
- **Not for everything.** Databases like Azure SQL, storage accounts and Key Vault have their own ways. Active Directory: better a running domain controller in the second region.
- **Not automatic.** A person decides to fail over.

## Before you begin

| Check | Why |
|---|---|
| Quota in the second region | Otherwise the servers can't start there. Ask for it now |
| Are the VM sizes available there? | Not every region has everything |
| Network with **other** addresses | So that both can be connected at the same time |
| Vault **not** in the first region | If that fails, you need the vault |
| Way out on port 443 to `Storage`, `AzureActiveDirectory`, `EventHub`, `AzureSiteRecovery`, `GuestAndHybridManagement` | For replication |
| Operating system and kernel are supported | [List](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-support-matrix) |
| How much data changes? | Normally at most 54 MB/s for each VM. For more there's *High Churn* |

You can also **reserve** servers in the second region. That costs money, but in a large disaster everybody wants servers at the same time.

## Turn it on

In the portal: the VM → **Backup + disaster recovery** → **Disaster recovery** → choose the region → **Advanced settings** → check network, disks and cache → **Start replication**.

For many servers, use the vault → **Site Recovery** → **Enable replication**, or Azure Policy.

The first copy takes hours. See [Replication Health](../replication-health/index.md).

Then set for each server, under **Network**: which subnet, which address, which security group and which load balancer it gets in the second region. If you forget that, it starts there, but nobody can reach it.

## Recovery plan

A plan starts many servers in the right order:

| Group | Servers | Afterwards |
|---|---|---|
| 1 | Domain controller, DNS | Check: do names work? |
| 2 | Databases | Check: is the database open? |
| 3 | Applications | |
| 4 | Web servers | Script: change DNS |

In the portal: the vault → **Recovery Plans (Site Recovery)**. Between the groups you can put scripts (Azure Automation) and steps for a person.

Also write down what's **not** in the plan: who decides, whom to inform, where the passwords are. Keep this paper where you can still read it if Azure or the office network fails.

## Test it

At least twice a year, with a [test failover](../failover/index.md#test). It doesn't disturb the real servers.

## Within a region

Site Recovery can also copy from one zone to another in the same region. That helps against the failure of a data center, but not of a region. For new systems, [zones](../../compute/availability-zones/index.md) with several running servers are better.

## Sources

- [How it works](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-architecture)
- [What is supported](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-support-matrix)
- [Network](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-about-networking)
- [Recovery plans](https://learn.microsoft.com/azure/site-recovery/site-recovery-create-recovery-plans)

## See also

- [Failover](../failover/index.md)
- [Azure Backup](../azure-backup/index.md)
