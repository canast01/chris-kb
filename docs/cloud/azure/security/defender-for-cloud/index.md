---
tags:
  - azure
  - security
description: "Microsoft Defender for Cloud: what's free, which paid plans are worth it, turn it on for all subscriptions, who gets the alerts, and what to do with one."
---
# Defender for Cloud

<div class="kb-summary">
Defender for Cloud does two things: it shows what's set up badly, and it raises an alarm during attacks. The first is free, the second costs money for each resource.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Your subscriptions"
f: "Free:\nadvice, score"
p: "Paid plans:\nalerts about attacks"
m: "Security team"
s: "Sentinel or\nother SIEM"

r -> f -> m
r -> p -> m
p -> s
```

## Before you begin

- To turn on plans: **Security Admin** or **Owner** of the subscription. To read: **Security Reader**.
- Plans cost money for each server, database or storage account, from the first hour. Many have 30 free days. Look at the estimate under **Environment settings** → **Cost calculator** first.
- Some functions are moving from the Azure portal to the [Defender portal](https://security.microsoft.com). Menus can differ from this page.

## What's free, what isn't?

| Free (*Foundational CSPM*) | Paid |
|---|---|
| Advice on settings | Alerts about attacks |
| [Secure Score](../secure-score/index.md) | Search for security gaps on servers |
| Comparison with Microsoft's own standard | Other standards such as ISO 27001 or PCI |
| | Paths an attacker could take (*Defender CSPM*) |

## Which plan is worth it?

| Plan | Protects against | Advice |
|---|---|---|
| Servers, Plan 1 | Malware; contains Defender for Endpoint | Minimum for all servers |
| Servers, Plan 2 | Also search without an agent, watching files, [JIT](../hardening/index.md) | Servers with important data |
| Storage | Strange access, optional malware scan | If outsiders upload files. Set a monthly limit for the scan |
| Databases | Attacks through SQL, strange logins | Production |
| Key Vault | Unusual access to secrets | Cheap, turn it on |
| Resource Manager | Attackers with stolen admin rights | Turn it on for each subscription |
| App Service | Attacks on websites | If they're public |
| Containers | Gaps in images, attacks in the cluster | With Kubernetes |

If money is short: Resource Manager, Key Vault and Servers Plan 1 first.

## Turn it on

```bash
az security pricing list --query "value[].{plan:name, tier:pricingTier, sub:subPlan}" --output table
az security pricing create --name KeyVaults --tier Standard
az security pricing create --name Arm --tier Standard
az security pricing create --name VirtualMachines --tier Standard --subplan P1
```

`Standard` means paid, `Free` means off. The commands apply to the current subscription. For all, also future ones, use Azure Policy at the management group (*Configure Microsoft Defender for ... to be enabled*).

## Who gets the alerts?

As standard, mails go only to owners, and only for serious alerts. Under **Environment settings** → subscription → **Email notifications**, enter a group address of the security team. Test it with **Security alerts** → **Sample alerts**.

If you have a SIEM, connect it: Microsoft Sentinel has a ready connector; others get the data with **Continuous export** through Event Hubs.

## An alert comes

1. Read what happened and **which account and resource** are named.
2. Ask the team: was it you? Security tests and new scripts often look like attacks.
3. If not: turn off the account, separate the machine, keep a snapshot. See [An attack?](../index.md#an-attack)
4. Look for the same account and the same address in other places.
5. Close the alert with a reason.

If the same false alarm comes each week, create a **suppression rule**, as narrow as possible and **with an end date**.

```bash
az security alert list --query "[?status=='Active'].{severity:severity, name:alertDisplayName, on:compromisedEntity, time:timeGeneratedUtc}" --output table
```

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Server isn't protected although the plan is on | Defender for Endpoint isn't installed, no way out to the internet, old system | **Inventory**, look at the server |
| Bill is higher than expected | New subscriptions, scan of storage without a limit | Limit for the scan, choose the plan for each resource |
| Advice is still there after the repair | Checks run only every 12 to 24 hours | Wait a day |

## Sources

- [Overview](https://learn.microsoft.com/azure/defender-for-cloud/defender-for-cloud-introduction)
- [Plans for servers](https://learn.microsoft.com/azure/defender-for-cloud/defender-for-servers-overview)
- [Alerts](https://learn.microsoft.com/azure/defender-for-cloud/managing-and-responding-alerts)
- [Prices](https://azure.microsoft.com/pricing/details/defender-for-cloud/)

## See also

- [Secure Score](../secure-score/index.md)
- [Hardening](../hardening/index.md)
