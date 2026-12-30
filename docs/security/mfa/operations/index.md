---
tags:
  - operations
  - security
description: "Register, reset and require MFA in Microsoft Entra ID, set up MFA for vCenter, and find users who have not registered."
---
# Multi-Factor Authentication — Procedures

<div class="kb-summary">
How to register, reset and require MFA in Microsoft Entra ID, and how to get MFA for vCenter.

*Applies to: Microsoft Entra ID (formerly Azure AD), and vCenter Server 7.0 and later*
</div>

## Before you begin

- **Role:** Authentication Administrator to help users. Conditional Access Administrator to change policies. Resetting an administrator's MFA needs a higher role
- **Emergency accounts:** have at least two, keep them out of the policies you change, and test them first. They need strong MFA of their own, such as a passkey (FIDO2 security key), because Microsoft requires MFA for its admin portals
- **Risk:** a wrong Conditional Access policy can lock out everyone, including you. Start with **Report-only**

## Register a User

Users set up the Authenticator app themselves. An administrator can't scan the code for them.

1. Give the new user a **Temporary Access Pass**: open **Entra ID > Users**, choose the user, then **Authentication methods > Add authentication method > Temporary Access Pass**. It must be turned on in the authentication methods policy.
2. Give it to the user in person or on a verified call. It works like a password for a short time.
3. The user opens `https://mysignins.microsoft.com/security-info`, signs in with the pass, and adds the Authenticator app or a passkey.
4. The user adds a **second** method, in case the phone is lost. SMS is the weakest choice.

## Reset MFA for a User

Attackers often ask help desks for exactly this. Do step 1 every time.

```d2
direction: down
a: "User lost the phone"
b: "1. Is this really the user?" {shape: diamond}
x: "Stop. Tell the security team"
s: "Was the phone stolen, or\ndid they get strange prompts?" {shape: diamond}
y: "Possible attack: also reset the password\nand tell the security team"
c: "2. Require re-register MFA"
d: "3. Revoke sessions"
e: "4. Temporary Access Pass,\nthen register again"
a -> b
b -> x: no
b -> s: yes
s -> y: yes
s -> c: no
y -> c
c -> d
d -> e
```

1. Check who is asking, in the way your company has approved. See [Account Unlock Runbook](../../operations/runbooks/account-unlock/index.md#step-1-check-who-is-asking).
2. In **Entra ID > Users**, open the user, then **Authentication methods**, and choose **Require re-register MFA**. This removes phone numbers, Authenticator apps and software codes. Check the list for passkeys the user no longer has, and delete those yourself.
3. Choose **Revoke sessions**, so old sign-ins must be done again.
4. Give a Temporary Access Pass, and let the user register the new phone.
5. Write in the ticket how you checked the user.

## Require MFA for Everyone

1. In the Entra admin center, go to **Entra ID > Conditional Access > Policies > New policy**.
2. **Users:** include **All users**. Exclude the emergency accounts and, if you use Entra Connect, the role **Directory Synchronization Accounts**.
3. **Target resources:** include **All resources**.
4. **Grant:** **Grant access**, then **Require authentication strength > Multifactor authentication strength**. For administrators, use the phishing-resistant strength.
5. Set **Enable policy** to **Report-only** and create it.
6. Look at the sign-in logs for at least a week. Find accounts that would have failed.
7. Switch it to **On** for a pilot group first, then for everyone.

A user who hasn't registered is asked to do so the next time MFA is required. So you don't need a **Block access** policy to make people register, and one can lock them out.

## Service Accounts

A service can't answer an MFA prompt. From best to worst:

1. **Use a managed identity or a service principal** instead of a user account. Conditional Access policies for users don't block service principals. Policies that target service principals need a Workload Identities Premium license.
2. **If it must stay a user account,** exclude only that account from the MFA policy. Then add a second policy that blocks it from every place except its known addresses. Record the owner, the reason and an end date.

## MFA for vCenter

vCenter has no MFA switch of its own for local users. It gets MFA from an outside identity provider:

| Provider | Needs |
|---|---|
| AD FS | vSphere 7.0 or later |
| Okta | vSphere 8.0 Update 1 or later |
| Microsoft Entra ID | vSphere 8.0 Update 2 or later |
| PingFederate | vSphere 8.0 Update 3 or later |

!!! danger "vCenter doesn't support RADIUS"
    Broadcom says that vCenter Single Sign-On "does not support RADIUS authentication". There is no RADIUS setting in the vSphere Client.

vSphere 7 and 8 also support smart cards and native RSA SecurID. Broadcom has deprecated those built-in options in version 9.0, so choose an identity provider for anything new.

1. Check the version of vCenter in the table.
2. Follow Broadcom's guide for your provider. For Entra ID, vCenter uses OpenID Connect, not SAML.
3. The provider **replaces** vCenter's own sign-in for domain users. Before you switch, check that `administrator@vsphere.local` works, and list the scripts and backup products that sign in with a domain account.
4. Turn on MFA in the provider, for example with a Conditional Access policy.
5. `administrator@vsphere.local` doesn't get MFA. Keep its password in the vault, and send an alert each time it is used.

## Find Users Without MFA

In the Entra admin center, open **Entra ID > Authentication methods > User registration details**. Or use PowerShell with the Reports Reader role:

```powershell
Connect-MgGraph -Scopes 'AuditLog.Read.All'
Get-MgReportAuthenticationMethodUserRegistrationDetail -All |
  Where-Object { -not $_.IsMfaRegistered } |
  Select-Object UserPrincipalName, IsAdmin, UserType |
  Sort-Object IsAdmin -Descending |
  Export-Csv .\no-mfa.csv -NoTypeInformation
```

Start with the rows where `IsAdmin` is `True`. Disabled accounts aren't in this report.

## Verify

- [ ] A test user gets the MFA prompt, and can sign in after approving it
- [ ] The same user is refused after denying it
- [ ] The emergency accounts can still sign in
- [ ] The sign-in log shows the policy you expected
- [ ] Services and scripts still run

## See also

- [Multi-Factor Authentication](../index.md)
- [MFA FAQ](faq.md)
- [Authentication Failures](../../troubleshooting/authentication-failures/index.md)
- [Microsoft: manage user authentication methods](https://learn.microsoft.com/entra/identity/authentication/howto-mfa-userdevicesettings)
- [Broadcom: MFA for vCenter Server 8.0](https://knowledge.broadcom.com/external/article/436096)
