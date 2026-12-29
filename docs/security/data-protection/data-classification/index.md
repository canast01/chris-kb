---
tags:
  - security
description: "Decide how sensitive data is, and check the Microsoft Purview sensitivity labels in your organization."
---
# Data Protection — Data Classification

<div class="kb-summary">
How sensitive is this data, and does it have the right label?

*Applies to: Microsoft Purview sensitivity labels*
</div>

```d2
direction: down

a: "New file or database"
b: "Would it hurt people or\nthe company if it leaked?" {shape: diamond}
c: "May everyone\nsee it?" {shape: diamond}
p: "Public"
i: "Internal"
d: "Very serious, or\na legal duty?" {shape: diamond}
f: "Confidential"
r: "Restricted"

a -> b
b -> c: no
c -> p: yes
c -> i: no
b -> d: yes
d -> f: no
d -> r: yes
```

## The four levels

This is an example. Your organization decides the names and the rules.

| Level | Example | What to do |
|---|---|---|
| Public | Website text | Nothing special |
| Internal | Work instructions | Staff only |
| Confidential | Customer details, contracts | Encrypt it. Give access by role |
| Restricted | Health data, passwords | Encrypt it. Give access to named people, and log it |

**Not sure? Choose the higher level**, and ask the data owner. [Data Governance](../data-governance/index.md) says who that is, and what each level needs.

## Before you begin

- You need PowerShell and an account with a role that may read labels in Microsoft Purview
- The commands here change nothing. To change labels, first test with a small group

## Check the labels in Microsoft Purview

These commands only read. Install the module once:

```powershell
Install-Module ExchangeOnlineManagement -Scope CurrentUser
```

Then sign in with an account that may read labels:

```powershell
Connect-IPPSSession

# All labels
Get-Label | Sort-Object Priority | Format-Table DisplayName, Priority, Guid

# All label policies, then the details of one
Get-LabelPolicy | Format-Table Name
Get-LabelPolicy -Identity "<policy name>" | Format-List

Disconnect-ExchangeOnline -Confirm:$false
```

**Label and policy are two things.** A label says how sensitive something is. A [policy](https://learn.microsoft.com/purview/create-sensitivity-labels) says who can see and use that label. A label without a policy doesn't show up for users.

## Something is wrong

| Problem | Check |
|---|---|
| A user can't see a label | Is the label in a policy? Is the user in that policy? |
| A user sees the wrong default label | Is the user in two policies? The order of the policies matters |
| A new label isn't there yet | Changes need time to reach everyone. Sign out of Office and in again |
| `Get-Label` isn't found | You aren't connected, or your account has no rights for labels |

!!! warning "Don't delete a label that is in use"
    Read [Microsoft's page](https://learn.microsoft.com/purview/create-sensitivity-labels) about removing labels first. It's safer to take the label out of the policy, so nobody can choose it any more.

## Next

- [Data Encryption](../data-encryption/index.md)
- [Data Retention Policy](../data-retention-policy/index.md): how long to keep data
