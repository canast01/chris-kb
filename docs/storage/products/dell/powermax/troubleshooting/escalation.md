---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Dell PowerMax escalation: Dell support channels from the Solutions Enabler 10.5 guide, licensing help, and the read-only SYMCLI output to collect for a case."
---
# PowerMax — Escalation

<div class="kb-summary">
How to escalate a Dell PowerMax problem: where Dell's Solutions Enabler guide says to get support and licensing help, and the read-only SYMCLI output to collect before you open a case.

*Applies to: PowerMax 2500 / 8500 running PowerMaxOS 10.x*
</div>

![PowerMax — Escalation](../../../../../assets/storage-dell-powermax-troubleshooting-escalation.svg)

## Before you begin

<!-- b1-pm2 -->
Support channels and commands come from Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User
Guide**. All commands here only read information. Never send passwords or private keys in a support case.

## Where to Get Help

From the guide's "Where to get help" section:

| Need | Where |
|---|---|
| Technical support, documentation, software updates | [Dell Online Support](https://www.dell.com/support/home) (registration required) and the PowerMax Info Hub |
| Product-specific support pages, Live Chat | Dell Online Support, Product Support |
| Licence files and entitlements | Service Center on Dell Online Support, following your License Authorization Code (LAC) letter |
| Errors applying licence files through Solutions Enabler | Dell Customer Support |
| Missing LAC letter | Dell's worldwide Licensing team (`licensing@dell.com`) |
| Service procedures | SolVe Online |

## What to Collect

```text
symcli
symcfg list
symcfg list -v -sid <SymmID>
symcfg list -dir all -sid <SymmID>
symevent list -sid <SymmID> -start <hh:mm> -end <hh:mm> -v
symaudit list -sid <SymmID> -start_date <mm/dd/yyyy:hh:mm:ss> -end_date <mm/dd/yyyy:hh:mm:ss> -v
```

Add what fits the problem:

| Problem | Also collect |
|---|---|
| Host can't see storage | `symaccess -sid <SymmID> show view <MvName> -detail` and `symaccess list logins -sid <SymmID>` |
| Capacity | `symcfg -sid <SymmID> list -srp -detail` |
| SnapVX | `symsnapvx -sid <SymmID> list` |
| SRDF | `symrdf -g <DgName> query` |

Also note: when it started, what changed (the audit log helps), what's affected, and the business impact.

## Severity

Agree severity with Dell when you open the case. Data unavailability or risk to data is the highest; say so
clearly, and stay available while Dell works on it.

## Verify

- The case number, severity and Dell contact are recorded in your incident ticket
- The collected output is attached to the case

---

## See also

- [PowerMax — Diagnostics](../diagnostics/)
- [PowerMax — Common Issues](../common-issues/)

---
