---
tags:
  - mfa
  - faq
  - operations
description: "Short answers about unexpected MFA prompts, lost phones, locked-out administrators, too many prompts, and moving away from SMS."
---
# Multi-Factor Authentication — FAQ

<div class="kb-summary">
Short answers to common questions about MFA.

*Applies to: Microsoft Entra ID (formerly Azure AD)*
</div>

## Where to Start

```d2
direction: down
a: "What happened?" {shape: diamond}
b: "A prompt the user\ndidn't ask for"
c: "Lost phone"
d: "Too many prompts"
e: "Possible attack: deny it,\nreset the password, revoke sessions"
f: "Check who it is,\nthen reset MFA"
g: "See which rule asked,\nin the sign-in log"
a -> b
a -> c
a -> d
b -> e
c -> f
d -> g
```

## Possible Attacks

### A user gets prompts they didn't ask for. What does it mean?

Someone probably has the user's password and is trying to sign in. Act straight away:

1. Tell the user to deny the prompt, and never to enter a number that someone gives them.
2. Reset the password and choose **Revoke sessions**.
3. Look at the user's sign-in log for sign-ins that worked, and for unknown places.
4. Check the user's authentication methods. Delete any that the user doesn't recognize.
5. Tell the security team, even if nothing got through.

Number matching is already on for all Microsoft Authenticator push prompts, and users can't turn it off. You can also show the application name and location in the prompt, and turn on **Report suspicious activity**.

### Is SMS good enough?

It's better than only a password, but it's the weakest choice. A fake sign-in page can ask for the code, and phone numbers can be stolen. Don't use it for administrators.

## Problems

### A user lost their phone. What now?

First check that it's really the user. Attackers often use this story. Then follow [Reset MFA for a User](index.md#reset-mfa-for-a-user).

### An administrator is locked out. Can I bypass MFA?

Don't turn off the policy. Another administrator with the right role can create a Temporary Access Pass:

```powershell
Connect-MgGraph -Scopes 'UserAuthenticationMethod.ReadWrite.All'
New-MgUserAuthenticationTemporaryAccessPassMethod -UserId 'admin@example.com' -BodyParameter @{
  lifetimeInMinutes = 60
  isUsableOnce      = $true
}
```

The pass is shown only once. Give it to the person directly, never by email. If no administrator can sign in, use an emergency account, and record why.

### Users see too many prompts. What can I change?

Fewer prompts are safer, because people stop approving without thinking.

- **Join devices to Entra ID,** so one sign-in covers all applications
- **Check for old settings.** **Remember multifactor authentication** together with other session settings can cause **more** prompts. Microsoft suggests using the Conditional Access setting **Sign-in frequency** instead
- **Don't set a short sign-in frequency for everyone.** Keep it for administrators and sensitive applications
- **See which rule asked.** In the sign-in log, open **Authentication Details** and look at the session lifetime policies

Be careful with "no MFA from the office network". An attacker who gets inside then needs only a password.

## Changes

### How do I turn on passkeys?

1. Go to **Entra ID > Authentication methods > Policies > Passkey (FIDO2)**.
2. Turn it on for a pilot group.
3. Users add a passkey at `https://mysignins.microsoft.com/security-info`. They must have done MFA in the last five minutes.
4. When all administrators have registered one, require the **Phishing-resistant MFA** strength for them. If you do it earlier, you can lock them out.

### How do I move users away from SMS?

1. Turn on the Authenticator app and passkeys.
2. List who has only SMS or a phone call.
3. Tell them the date, and help them to register something else.
4. After the date, turn SMS off for a small group first, then for everyone. A user with nothing else registered can't sign in, so check the list again before each step.

### Do scripts and services need MFA?

A service can't answer a prompt. Use a managed identity or a service principal. User accounts in scripts are caught by Microsoft's own MFA rule for Azure. See [Changes to Know About](../release-notes.md).

## See also

- [Multi-Factor Authentication](../index.md)
- [MFA Procedures](index.md)
- [Account Unlock Runbook](../../operations/runbooks/account-unlock/index.md)
- [Microsoft: number matching](https://learn.microsoft.com/entra/identity/authentication/how-to-mfa-number-match)
- [Microsoft: sign-in prompts and session length](https://learn.microsoft.com/entra/identity/authentication/concepts-azure-multi-factor-authentication-prompts-session-lifetime)
