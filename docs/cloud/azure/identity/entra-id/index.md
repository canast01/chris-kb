---
tags:
  - azure
  - identity
description: "Microsoft Entra ID in practice: user types, emergency accounts, synchronization with Active Directory, licenses, deleted users, and the 2027 deadline."
---
# Microsoft Entra ID

<div class="kb-summary">
Entra ID is the directory for Azure and Microsoft 365. It was called Azure Active Directory. It isn't Active Directory in the cloud: there are no domain controllers, no group policies and no LDAP.

*Applies to: Microsoft Entra ID*
</div>

```d2
direction: right

ad: "Active Directory\n(your data center)"
s: "Cloud Sync or\nConnect Sync"
e: "Entra ID tenant"
g: "Guests"
az: "Azure subscriptions"
m: "Microsoft 365\nand other apps"

ad -> s -> e
g -> e
e -> az
e -> m
```

!!! warning "Deadline: April 7, 2027"
    Entra Connect Sync **stops synchronizing** on that date if it's older than version **2.6.84.0** or doesn't use application-based authentication. Check your version now. The installer is only in the [Entra admin center](https://entra.microsoft.com).

## Kinds of accounts

| Kind | For | Attention |
|---|---|---|
| Member | Your own people | |
| Guest | People from other companies | They stay until somebody removes them |
| Service principal | An application | It can have secrets that expire |
| Managed identity | An application in Azure | No password. The best choice |

## Emergency accounts

If a wrong rule or a broken second factor locks out all administrators, only these accounts help. You need **at least two**:

- Only in the cloud, with the domain `*.onmicrosoft.com`, not synchronized.
- Role Global Administrator, always active, **not** only on request.
- A passkey (FIDO2 key) or certificate. The second factor that Microsoft requires for the admin portals also applies to these accounts, so a password alone isn't enough.
- Different from the normal administrators, and not tied to one person's phone.
- **Excluded from Conditional Access rules** that block or limit sign-in.
- Keys in two different safe places.
- An alert for every sign-in. A test at least every 90 days.

## Synchronization with Active Directory

| Tool | When |
|---|---|
| **Cloud Sync** | Microsoft's recommendation if it supports what you need. Small agents, several for reliability |
| **Connect Sync** | For cases that Cloud Sync can't do yet. One active server, and one in staging mode |

And how people sign in:

| Method | Password check | If your data center is down |
|---|---|---|
| Password hash synchronization | In the cloud | Sign-in works |
| Pass-through authentication | On your domain controllers | Sign-in fails |
| Federation (AD FS) | On your AD FS servers | Sign-in fails |

Password hash synchronization is the best choice for most companies. It also tells you when passwords have leaked. Turn it on even if you use another method.

Protect the synchronization server like a domain controller. Whoever controls it can control accounts in the cloud. Don't synchronize administrators of the cloud from Active Directory.

When did it last synchronize?

```bash
az rest --method GET --url 'https://graph.microsoft.com/v1.0/organization?$select=displayName,onPremisesSyncEnabled,onPremisesLastSyncDateTime' \
  --query "value[0]"
```

Write the address in **single** quotes. In double quotes, the shell replaces `$select` with nothing. On the Connect Sync server itself: `Get-ADSyncScheduler`.

## Somebody leaves

1. Turn the account off, and don't delete it yet.
2. Revoke the sessions: Entra admin center → the user → **Revoke sessions**. Otherwise some sessions keep working for a while.
3. Check what belongs to them: applications, groups, subscriptions, automation.
4. For synchronized accounts, do this in Active Directory. Otherwise the next synchronization can undo it.
5. Delete the account later. You can restore it **for 30 days**.

## Licenses

| | Free | P1 | P2 |
|---|---|---|---|
| Users, groups, single sign-on | Yes | Yes | Yes |
| Second factor | Yes, with security defaults | Yes | Yes |
| Conditional Access, dynamic groups | No | Yes | Yes |
| Rules based on risk | No | No | Yes |
| Privileged Identity Management | No | No | Yes |

Without P1, turn on **security defaults**. They require a second factor and block old protocols.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| New user isn't in the cloud | Not in a synchronized OU, or a duplicate address | Read the errors in Entra Connect Health |
| Change in the cloud isn't possible | The account comes from Active Directory | Change it there |
| "You don't have access" | Conditional Access | **Sign-in logs** → the entry → **Conditional Access** |
| All administrators are locked out | Wrong rule | Use an emergency account |

## Sources

- [Emergency access accounts](https://learn.microsoft.com/entra/identity/role-based-access-control/security-emergency-access)
- [Entra Connect: version required by April 2027](https://learn.microsoft.com/entra/identity/hybrid/connect/harden-update-ad-fs-pingfederate)
- [Choose the authentication method](https://learn.microsoft.com/entra/identity/hybrid/connect/choose-ad-authn)
- [Second factor is required for admin portals](https://learn.microsoft.com/entra/identity/authentication/concept-mandatory-multifactor-authentication)

## See also

- [Conditional Access](../conditional-access/index.md)
- [Groups](../groups/index.md)
