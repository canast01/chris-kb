---
tags:
  - azure
  - security
description: "Azure authentication: which second factor, rules that block most attacks, emergency accounts, sign-ins for programs, hybrid accounts, and searches for attacks."
---
# Azure — Authentication

<div class="kb-summary">
A password alone no longer protects anything. This page shows which second factor is good, how to block old sign-ins, and how to get in if everything fails.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

u: "User"
e: "Entra ID"
ca: "Rules:\nwho, where, which device"
az: "Azure"
eg: "Emergency account"

u -> e -> ca -> az
eg -> az: "if the rules\nare wrong"
```

## Before you begin

- You need **Conditional Access Administrator** or **Security Administrator** for the rules.
- The emergency accounts must work **before** you change a rule. Otherwise you may lock out everybody, yourself included.
- Test each rule in *report-only* for some days.

## Which second factor?

| Method | How good? |
|---|---|
| Passkey, FIDO2 key, Windows Hello, certificate | **Best.** Doesn't work on a false website |
| Authenticator app with a number | Good, but can be caught by a false website |
| Code from an app or hardware token | The same |
| SMS or call | Weak. Only if there's nothing else |

Microsoft **demands** a second factor for the Azure portal since 2024, and since October 2025 step by step for the CLI, PowerShell and tools too, if they change something. This applies to emergency accounts as well. **Scripts that sign in as a user with a password stop working.** Change them to a managed identity or an app.

## Rules that block most attacks

| Rule | For |
|---|---|
| Second factor for all users, all apps | Everybody |
| *Phishing-resistant* factor | Admin roles |
| Block old sign-in methods (*legacy authentication*) | Everybody |
| Block the *device code flow* | Everybody, except where you really need it |
| Azure administration only from company devices | Admins |

This needs Entra ID P1. How to build and test them: [Conditional Access](../../identity/conditional-access/index.md). Without P1, turn on the *security defaults*: free, but without exceptions.

## Emergency accounts

For the day when a rule is wrong, or your company sign-in is broken:

- **Two** accounts, only in the cloud, with a name ending in `.onmicrosoft.com`.
- Permanent *Global Administrator*.
- Sign in with a **passkey on a hardware key**. The keys lie in two safes at different places.
- One of them, better both, excluded from your Conditional Access rules.
- An **alert** for each sign-in with them.
- **Test** them at least every 90 days, and after somebody with access to the safe leaves.

```kusto
SigninLogs
| where UserId in ("<object-id-1>", "<object-id-2>")
| project TimeGenerated, UserPrincipalName, IPAddress, ResultType, AppDisplayName
```

## Programs

A program must not sign in as a person. See [Access Control](../access-control/index.md#programs). For GitHub, for example, no password is needed:

```bash
az ad app federated-credential create --id <app-id> --parameters '{
  "name": "github-main",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<organization>/<repository>:ref:refs/heads/main",
  "audiences": ["api://AzureADTokenExchange"]
}'
```

Write the `subject` exactly. If it's too open, other branches can sign in too.

## Accounts from your own Active Directory

- Use **password hash sync**. Then people can work if your own servers are down, and Microsoft can warn you about stolen passwords.
- The server with *Entra Connect* is as important as a domain controller. Protect it in the same way.
- **Don't** synchronize admin accounts of the own network to the cloud, and don't use cloud admins locally. Otherwise an attack goes from one to the other.

## Find attacks

Many wrong passwords from one address:

```kusto
SigninLogs
| where TimeGenerated > ago(1d) and ResultType in ("50126", "50053")
| summarize Attempts = count(), Users = dcount(UserPrincipalName) by IPAddress
| where Users > 10
| order by Users desc
```

Sign-ins that still use only a password:

```kusto
SigninLogs
| where TimeGenerated > ago(7d) and ResultType == "0" and AuthenticationRequirement == "singleFactorAuthentication"
| summarize count() by UserPrincipalName, AppDisplayName
| order by count_ desc
```

| Code | Meaning |
|---|---|
| 50126 | Wrong name or password |
| 50053 | Locked after too many attempts, or bad address |
| 50057 | Account is disabled |
| 50074, 50076 | Second factor is needed |
| 53003 | Blocked by a rule |
| 500121 | Second factor failed or was refused |

## Sources

- [Second factor is mandatory](https://learn.microsoft.com/entra/identity/authentication/concept-mandatory-multifactor-authentication)
- [Emergency accounts](https://learn.microsoft.com/entra/identity/role-based-access-control/security-emergency-access)
- [Error codes](https://learn.microsoft.com/entra/identity-platform/reference-error-codes)
- [Federation](https://learn.microsoft.com/entra/workload-id/workload-identity-federation)

## See also

- [Conditional Access](../../identity/conditional-access/index.md)
- [Microsoft Entra ID](../../identity/entra-id/index.md)
