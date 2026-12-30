---
tags:
  - security
  - mfa
search:
  boost: 1.5
description: "Which MFA methods resist phishing, where MFA matters most, and what to check each week in Microsoft Entra ID."
---
# Multi-Factor Authentication (MFA)

<div class="kb-summary">
MFA asks for a second proof besides the password, such as a security key or an app. This page helps you choose a method and check that it is working.

*Applies to: Microsoft Entra ID (formerly Azure AD). The advice on methods applies to other providers too*
</div>

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="operations/"><strong>Procedures</strong><span>Register and reset users, require MFA, set up MFA for vCenter, find users without it.</span></a>
<a class="kb-card" href="operations/faq/"><strong>FAQ</strong><span>Unexpected prompts, lost phones, too many prompts, moving away from SMS.</span></a>
<a class="kb-card" href="release-notes/"><strong>Changes to Know About</strong><span>Microsoft's MFA deadlines and what they affect.</span></a>
</div>

## Don't Lock Yourself Out

- **Keep two emergency accounts** with their own security keys, and test them. A wrong policy can lock out everyone
- **Two methods for each user,** so a lost phone isn't an emergency

## How It Works

```d2
direction: down
u: "User enters name and password,\nor uses a passkey"
c: "Conditional Access:\ndoes this sign-in need MFA?" {shape: diamond}
m: "Has the user already done MFA\nin this session?" {shape: diamond}
p: "Ask for the second proof"
r: "Was it approved?" {shape: diamond}
ok: "Access given"
no: "Access refused.\nThe sign-in log says why"
u -> c
c -> ok: no
c -> m: yes
m -> ok: yes
m -> p: no
p -> r
r -> ok: yes
r -> no: no
```

## Choose a Method

"Resists phishing" means that a fake sign-in page can't use what the user enters.

| Method | Resists phishing? | Good for |
|---|---|---|
| Passkey (FIDO2), on a security key or in an app | Yes | Everyone. **Required choice for administrators** |
| Windows Hello for Business | Yes | Users with their own Windows PC |
| Smart card or certificate | Yes | Companies that already run a certificate service |
| Authenticator app, with number matching | No, but it stops accidental approvals | Users without a passkey yet |
| Six-digit code from an app or token | No | Places without a phone signal |
| SMS or phone call | No. Also open to stolen phone numbers | Last choice |

## Where to Start

1. Administrators, with a phishing-resistant method
2. Remote access: VPN, remote desktop gateways, jump servers
3. Email and other cloud services
4. Backup, virtualization and storage consoles. Attackers go for these to stop you from recovering
5. Everyone else

## Weekly Checks

| Check | Where in the Entra admin center |
|---|---|
| Who has no MFA, especially administrators | **Authentication methods > User registration details** |
| Failed or refused MFA prompts | **Sign-in logs**, then a sign-in's **Authentication Details** tab |
| Was an emergency account used? | **Sign-in logs**, filtered on that account. Better: send an alert |
| Who was removed from an MFA policy | **Audit logs**, category **Policy** |

The first one also works in PowerShell. See [Find Users Without MFA](operations/index.md#find-users-without-mfa).

!!! warning "Old PowerShell commands"
    Commands with `Msol` in the name belong to the MSOnline module, which Microsoft has retired. Use Microsoft Graph PowerShell, for example `Get-MgUser`.

## See also

- [MFA Procedures](operations/index.md)
- [SAML Configuration](../saml-configuration/index.md)
- [Access Review](../access-review/index.md)
- [Microsoft: phishing-resistant MFA for administrators](https://learn.microsoft.com/entra/identity/conditional-access/policy-admin-phish-resistant-mfa)
