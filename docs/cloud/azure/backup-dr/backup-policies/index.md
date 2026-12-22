---
tags:
  - azure
  - backup
  - disaster-recovery
description: "Azure Backup policies: standard or enhanced, a sensible example, create one from a file, what happens to old backups when you change it, and costs."
---
# Backup Policies

<div class="kb-summary">
A policy says when a backup is made and how long it stays. You assign one policy to many servers.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p: "Policy:\nevery day at 22:00"
d: "30 days"
w: "12 weeks"
m: "12 months"
y: "7 years"

p -> d: "each day"
p -> w: "Sunday"
p -> m: "first Sunday"
p -> y: "January"
```

## Standard or enhanced?

| | Standard | Enhanced |
|---|---|---|
| How often | Once a day or week | Up to every 4 hours |
| Fast snapshots stay | 1 to 5 days | 1 to 30 days |
| Premium SSD v2, Ultra Disk | No | Yes |
| Snapshots survive the loss of a zone | No | Yes |
| Cost of snapshots | Less | More |

Take **enhanced** for new servers. You can change from standard to enhanced, but **not back**.

## How long?

| What | Example |
|---|---|
| Fast snapshots | 7 days |
| Every day | 30 days |
| Every week | 12 weeks |
| Every month | 12 months |
| Every year | Only if a law or contract asks for it |

Attackers are often in the network for weeks before anybody notices. So 7 days are too few. Every long period costs money each month; ask the owner of the data, and write down the answer.

## Create one

The easiest way: make it once in the portal, and then save it as a file.

```bash
az backup policy list --resource-group <rg> --vault-name <vault> --query "[].name" --output table
az backup policy show --resource-group <rg> --vault-name <vault> --name <policy> > policy.json
# change the name and the times in the file
az backup policy create --resource-group <rg> --vault-name <vault> --name <new> --policy @policy.json --backup-management-type AzureIaasVM
```

Check the **time zone** in the file. If nothing is there, it's UTC. A backup "at 22:00" then runs at another hour than you think.

Don't start all servers at the same minute. Two or three policies with different times are enough.

## Which policy has a server?

```bash
az backup item list --resource-group <rg> --vault-name <vault> --backup-management-type AzureIaasVM --workload-type VM \
  --query "[].{server:properties.friendlyName, policy:properties.policyName, last:properties.lastBackupTime, status:properties.lastBackupStatus}" --output table
```

Give a server another policy:

```bash
az backup item set-policy --resource-group <rg> --vault-name <vault> --container-name <vm> --name <vm> \
  --policy-name <policy> --backup-management-type AzureIaasVM --workload-type VM
```

## If you change a policy

!!! danger "Shorter time also deletes old backups"
    A change applies to **all** servers with this policy, and also to backups that already exist. If you go from 90 days to 30, everything between is deleted. Longer times apply to those still there.

Before you do it:

1. Which servers use this policy? See above.
2. Is there a rule that data must stay longer?
3. Better: make a new policy and move the servers one after the other.

An immutable vault doesn't allow a shorter time at all.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Policy can't be deleted | Servers still use it | Give them another one first |
| Server can't get the policy | Enhanced to standard isn't possible | Another enhanced policy |
| Backup runs at the wrong hour | Time zone | Change it in the policy |
| Costs grow | Long times, much changed data | Backup reports → *Optimize* |

## Sources

- [Enhanced policy](https://learn.microsoft.com/azure/backup/backup-azure-vms-enhanced-policy)
- [What a change does](https://learn.microsoft.com/azure/backup/backup-architecture)
- [Advice](https://learn.microsoft.com/azure/backup/guidance-best-practices)
- [Commands](https://learn.microsoft.com/cli/azure/backup/policy)

## See also

- [Recovery Services Vault](../recovery-services-vault/index.md)
- [Azure Backup](../azure-backup/index.md)
