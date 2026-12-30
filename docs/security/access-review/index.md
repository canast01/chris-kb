---
tags:
  - security
  - access-review
description: "What an access review checks, who does what, and how often, for Active Directory and Linux accounts."
---
# Access Review

<div class="kb-summary">
An access review checks that people and service accounts still need the access they have. This page covers who does what. The steps are in Procedures.

*Applies to: Active Directory on Windows Server 2016 and later, and Linux servers. Your own policy sets the dates and approvers*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Export the accounts, get decisions, make the changes and keep proof.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Old sign-in dates, nested groups, missed accounts and proof for auditors.</span></a>
</div>

## Plan the Review

- **Agree the scope:** which systems, which accounts and which date the lists were taken
- **Name the reviewers:** someone who knows why the access is needed. Nobody approves their own access
- **Protect the lists:** they show who has admin access. Keep them where only the review team can read them

## How a Review Works

```d2
direction: down
a: "1. Export accounts and groups"
b: "2. Send each list to its reviewer"
c: "Is the access still needed?" {shape: diamond}
d: "Keep it. Record who approved it"
e: "Remove it, with an approved change"
f: "Not sure, or no owner"
g: "Ask again. Don't delete it yet"
h: "3. Export again and compare"
i: "4. Store the proof"
a -> b
b -> c
c -> d: yes
c -> e: no
c -> f
f -> g
g -> c: "owner found"
d -> h
e -> h
h -> i
```

## How Often

These are common starting points, not rules from a vendor. Your security policy or auditor decides.

| Accounts | Example | Who reviews |
|---|---|---|
| Admin accounts and groups | Every 3 months | Security team and the system owner |
| Service accounts | Every 3 months | Application owner |
| Contractors and other outside accounts | Every month | The person who sponsors them |
| Shared accounts | Every 3 months | The named owner of the account |
| Normal users | Every 6 months | Line manager |

Don't wait for the next review when someone leaves or changes jobs. Remove that access as part of the leaving process.

## Checklist

- [ ] The lists cover every system in scope, and show the date they were taken
- [ ] Every admin group member is approved by name
- [ ] Every service account and shared account has an owner
- [ ] Contractor accounts match the list of current contracts
- [ ] Unused accounts were checked with an owner before being disabled
- [ ] A second export proves that the changes were made
- [ ] The decisions, exports and approvals are stored together

## See also

- [Access Review Procedures](operations/index.md)
- [Active Directory Access Control](../../compute/windows-server/active-directory/security/access-control.md)
- [Account Unlock Runbook](../operations/runbooks/account-unlock/index.md)
