---
tags:
  - commvault
  - security
description: "Sign-in to Commvault: two-factor, AD over LDAPS, SAML single sign-on, lockout after wrong passwords, access tokens and CyberArk."
---
# Commvault — Authentication

<div class="kb-summary">
How people and scripts prove who they are.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
p: "People"
s: "Scripts"
i: "Identity provider\n(SAML)"
c: "Command Center"
p -> i: "single sign-on\n+ second step"
p -> c: "local account\n+ second step"
i -> c
s -> c: "access token"
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a CommCell administrator
- **Changes:** **a mistake can lock people out.** Keep one administrator signed in while you test
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Two-Factor

After the password, a 6-digit code from an app on the phone.

1. **Manage > CommCell**, section **General**
2. Turn on **Enable two factor authentication**
3. Choose **All**. *User groups* is for a test with a few people
4. **Save**, and enter the code from your app. **Send PIN to Email** helps the first time

Tell people a week before. More: [Two-factor](https://documentation.commvault.com/11.44/software/enabling_two_factor_authentication_at_commcell_level_administrator.html).

!!! warning "It doesn't work for people with single sign-on"
    For them, Commvault doesn't ask for the code. Turn on the second step in **your identity provider**. If you don't, their password alone is enough.

## Active Directory

1. On the domain controller, test LDAPS with the program `ldp`: port **636**, with **SSL**
2. Add the domain in Command Center
3. Give rights to **AD groups**. See [Access Control](../access-control/index.md)

More: [Add a domain](https://documentation.commvault.com/11.44/software/enabling_single_sign_on_with_active_directory.html).

## Single Sign-On With SAML

Commvault works with Okta, Microsoft Entra ID, OneLogin, AD FS and others. Both sides exchange a file with metadata. More: [Add a SAML application](https://documentation.commvault.com/11.44/software/adding_saml_application.html).

**Keep one or two local administrators** for the day when the identity provider is down, or is attacked. Long password, two-factor, stored in a vault. Test them twice a year.

## Lock After Wrong Passwords

**Manage > CommCell > General > Limit user logon attempts**. For example: 5 wrong tries in 1 hour, then locked for 1 hour. It counts for the web interface, the console and the command line. More: [Limit logon attempts](https://documentation.commvault.com/11.44/software/limiting_user_logon_attempts.html).

## Scripts: Access Tokens

- **Profile > Access tokens > Add token**
- A token can do what its user can do. So make a user with few rights
- **Scope: Custom**, with only the addresses that the script needs
- **IP allowlist:** only the script computer
- You see it once. Don't put it into the script

The token expires soon, and the script renews it with the **refresh token**. More: [Create a token](https://documentation.commvault.com/11.44/software/creating_access_token.html), and our [scripts](../../operations/scripts/index.md).

## Passwords in a Vault

Commvault can read the passwords of the systems that it protects from **CyberArk**:

1. **Manage > Account > Security > Credential vault > Vault configuration**
2. **Add > CyberArk**. You need the application ID, a client certificate, and an access node that reaches the vault

More: [Add CyberArk](https://documentation.commvault.com/11.44/software/adding_cyberark_vault.html). CyberArk can also [manage Commvault's own accounts](https://documentation.commvault.com/11.44/software/integrating_with_cyberark_to_secure_commcell_user_accounts.html).

## See also

- [Access Control](../access-control/index.md)
- [Hardening](../hardening/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
