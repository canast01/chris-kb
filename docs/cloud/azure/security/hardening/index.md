---
tags:
  - azure
  - security
description: "Azure hardening checklist: subscription, network, servers, storage, and databases, find open doors with queries, just-in-time access, and prevent new mistakes with policy."
---
# Azure — Hardening

<div class="kb-summary">
Hardening means: turn off everything that nobody needs. This page is a list to work through, for one subscription and for each server.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

f: "1. Find\nopen doors"
c: "2. Close\none after another"
p: "3. Prevent\nwith policy"
k: "4. Check\nevery month"

f -> c -> p -> k
```

## Before you begin

- **Reader** for the searches, **Contributor** for repairs, **Resource Policy Contributor** for policies.
- Before you close a door, look who's using it: [flow logs](../../networking/network-watcher/index.md).
- One change at a time, and write down the old value.

## Find open doors

In **Resource Graph Explorer**, for all subscriptions at once.

Security rules that let the whole internet in to SSH or RDP:

```kusto
resources
| where type == "microsoft.network/networksecuritygroups"
| mv-expand rule = properties.securityRules
| extend p = rule.properties
| where p.access == "Allow" and p.direction == "Inbound"
| where p.sourceAddressPrefix in ("*", "Internet", "0.0.0.0/0")
| extend ports = strcat(tostring(p.destinationPortRange), ",", tostring(p.destinationPortRanges))
| where ports has_any ("22", "3389") or ports startswith "*"
| project name, resourceGroup, subscriptionId, rule = rule.name, ports
```

It doesn't find ranges such as `20-30`. So look at the rest of the rules from the internet too.

Storage accounts with weak settings:

```kusto
resources
| where type == "microsoft.storage/storageaccounts"
| extend public = properties.allowBlobPublicAccess, tls = properties.minimumTlsVersion, http = properties.supportsHttpsTrafficOnly
| where public != false or tls in ("TLS1_0", "TLS1_1") or http == false
| project name, resourceGroup, public, tls, http
```

Public addresses, and what they belong to:

```kusto
resources
| where type == "microsoft.network/publicipaddresses"
| project name, resourceGroup, ip = properties.ipAddress, usedBy = tostring(properties.ipConfiguration.id)
```

## The list

**Subscription**

- At most three permanent owners, others through PIM
- Activity log goes to a workspace
- Alerts for new rights and deleted locks: [Activity Log](../../monitoring/activity-log/index.md#alerts-that-are-worth-it)
- Locks on network, vaults and backup
- Only regions that you use are allowed

**Network**

- No SSH, RDP, WinRM or database port from the internet
- Administration through [Bastion](../../compute/virtual-machines/index.md) or VPN
- Each subnet has a security group
- Outgoing traffic goes through a firewall, at least from servers with important data

**Servers**

- Updates by plan: [Patching](../../compute/patching/index.md)
- *Trusted Launch* (Secure Boot and vTPM)
- Encryption at host
- Sign-in with Entra ID, no shared local accounts
- Defender for Endpoint runs
- SSH only with keys

**Storage and databases**

- Anonymous access is off
- TLS 1.2 or higher
- Access with keys is off, if the programs can do without
- Only through private endpoints
- Soft delete and versions are on
- Databases only with sign-in through Entra ID

## Close the management ports

Best: no public address at the server, access with **Azure Bastion**.

If that isn't possible, *Just-in-time access* (JIT) opens the port only on request, for one address and some hours. It needs Defender for Servers **Plan 2**. In the portal: **Defender for Cloud** → **Workload protections** → **Just-in-time VM access**. As standard, 3 hours are allowed; set it to one, and as the source only your company addresses.

## Settings inside the server

Microsoft publishes a *security baseline* for Windows and Linux. Azure Policy can compare your servers with it, also those connected through Arc (*Machine Configuration*). Start with **audit** only. Repairing automatically can stop programs that still need old methods.

## So that it stays

Build rules instead of controlling again and again. Good first ones, all ready in Azure Policy:

| Policy | Effect |
|---|---|
| Allowed locations | Deny |
| Storage accounts should prevent anonymous access | Deny |
| Secure transfer to storage accounts should be enabled | Deny |
| Management ports should be closed | Audit |
| Network interfaces should not have public IPs | Deny, with exceptions |

First **Audit** for some weeks, then **Deny**. How: [Azure Policy](../../governance/azure-policy/index.md).

## Sources

- [Checklist](https://learn.microsoft.com/azure/security/fundamentals/operational-checklist)
- [Microsoft cloud security benchmark](https://learn.microsoft.com/security/benchmark/azure/introduction)
- [Just-in-time access](https://learn.microsoft.com/azure/defender-for-cloud/just-in-time-access-overview)
- [Trusted Launch](https://learn.microsoft.com/azure/virtual-machines/trusted-launch)

## See also

- [Secure Score](../secure-score/index.md)
- [Network Security Groups](../../networking/network-security-groups/index.md)
