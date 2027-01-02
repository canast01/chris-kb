---
tags:
  - operations
  - security
description: "Security runbooks for daily work: unlock an account, renew a certificate, and a simple calendar for regular security checks."
---
# Security — Operational Runbooks

<div class="kb-summary">
Steps for common security tasks, and a calendar for the regular checks.

*Applies to: any company, as a starting point*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="account-unlock/"><strong>Account Unlock</strong><span>Check who is asking, find what locked it, then unlock.</span></a>
<a class="kb-card" href="certificate-renewal/"><strong>Certificate Renewal</strong><span>Renew without an outage, with a way back.</span></a>
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Every day:\nalerts"
b: "Every month:\naccounts, updates"
c: "Every quarter:\nadmins, firewall, restore"
e: "Every year:\nplan and outside test"
a -> b -> c -> e
```
## How to Use This

- These times are a **suggestion**. Your rules or your auditor may want something else
- Checks only look. For each change, get approval first
- Give every line an owner. A check without a name doesn't happen

## Calendar

### Every Day

- Look at alerts for admin and emergency accounts
- Look for many wrong sign-ins, or many locked accounts

### Every Month

- **Accounts:** who left, and who hasn't signed in for 90 days? Ask before you disable: [Access Review](../../access-review/operations/index.md)
- **Updates:** which systems are behind? [Patch Compliance](../../patch-compliance/operations/index.md)
- **Passwords in CyberArk:** which accounts failed? [Health Checks](../../products/cyberark/operations/health-checks/index.md)
- **Certificates:** which ones end soon? [Find all certificates](../../../networking/protocols/tls/expiration/index.md#find-all-certificates)

### Every Quarter

- **Admin groups:** does each person still need it?
- **Firewall rules:** rules with *any*, rules without an owner, rules that nobody uses
- **Restore:** get something back from a backup, and look at it
- **Security settings:** compare some servers with your standard

### Every Year

- A security test by somebody from **outside**
- Practice an emergency: who calls whom, and how, if e-mail doesn't work?
- Read these runbooks. Are the names and steps still right?

!!! note "Commands removed"
    The old page had a `cyberark-cli` command that isn't in CyberArk's documentation. Their tool for scripts is [CLIPasswordSDK](https://docs.cyberark.com/credential-providers/latest/en/content/cp%20and%20ascp/cli-application-password-sdk-egssyntax.htm). The old command also put a password on the command line, where other users of the server can see it.

## See also

- [Access Review](../../access-review/index.md)
- [Log Retention](../log-retention/index.md)
- [Security operations](../index.md)
