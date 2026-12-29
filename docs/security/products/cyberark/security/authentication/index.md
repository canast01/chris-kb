---
tags:
  - security
description: "Set up sign-in for CyberArk: Active Directory over LDAPS, multi-factor sign-in with SAML or RADIUS, script users, and credential files for components."
---
# CyberArk — Authentication

<div class="kb-summary">
How people, scripts and the CyberArk servers sign in.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
direction: right
p: "Person"
i: "SAML or RADIUS\nwith MFA"
w: "PVWA"
v: "Vault"
ad: "Active Directory\n(LDAPS)"
p -> i -> w -> v
v -> ad: "groups"
```

!!! note "What was checked"
    The facts come from the [vendor's PAM Self-Hosted documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm), read in December 2026. **Nothing was run on a real Vault.** Menus and file names can differ in your version.

    CyberArk belongs to Palo Alto Networks now, and its products are called **Idira**. In new versions, Windows services and menus say "Idira" instead of "CyberArk".

## Before you begin

- **Access:** a member of *Vault Admins*, and an administrator of the PVWA and the Vault
- **Changes:** keep one tested sign-in open while you change this. A mistake can lock everyone out
- **Names:** replace anything in `<angle_brackets>` with your own value

## Choose a Way

| Way | Use it for |
|---|---|
| **SAML** or **OIDC** | People. Your company's sign-in page does the MFA |
| **RADIUS** | People, if you have no SAML. Also for the PSM for SSH |
| **LDAP** | The groups from Active Directory. Alone, it has **no MFA** |
| **PKI** | People with a smart card |
| **CyberArk** | Built-in users, scripts and the servers |

The vendor says that **all** users and administrators should use MFA.

## Connect Active Directory

1. Create a user in Active Directory that can only read.
2. **Import the CA certificate** of your domain controllers into the Windows certificate store **on the Vault server**.
3. In the PVWA: **User Provisioning > LDAP Integration > New Domain**.
4. Use **LDAPS** with port 636. The default isn't encrypted, so check this.
5. Use at least two domain controllers, with their full names. The certificate must have the same names.
6. Choose which group gets which role. Use your own groups, and not *Domain Admins* or *Domain Users*.

The Vault doesn't use DNS. Put the names in its `hosts` file.

## SAML

1. In your identity provider, add an app for CyberArk. The reply address is:

    ```text
    https://<pvwa>/PasswordVault/api/auth/saml/logon
    ```

2. On **each** PVWA, copy `saml.config.template` to `saml.config`, and fill in the sign-in address, the name and the certificate of the provider.
3. In the PVWA: **Administration > Configuration Options > Options > Authentication Methods > saml**. Set *Enabled* to *Yes*.
4. Add the provider's address under **Access Restriction > AllowedReferrer**.
5. Test it in a private browser window, **before** you close your own session.
6. Turn on MFA in the identity provider, for everyone who uses this app.

Write down when the provider's certificate ends. On that day, nobody can sign in any more.

## RADIUS

RADIUS is set up **on the Vault**, and it needs a restart. Plan this.

1. Add the Vault **and the DR Vault** as clients on the RADIUS server. Use a long random secret.
2. Stop the Vault.
3. Save the secret in an encrypted file with `CAVaultManager SecureSecretFiles`. The vendor's command has the secret in it, so clear the command history afterwards.
4. Add the RADIUS server to `DBParm.ini`. See the [vendor's steps](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/radius-authentication.htm).
5. Start the Vault, look for errors in `italog.log`, and turn on *radius* in the PVWA. Set *RADIUS* for the users who should use it.
6. Do the same on the DR Vault.

## Turn Off What You Don't Need

When SAML or RADIUS works, hide the other ways on the sign-in page. Keep one emergency user with *CyberArk* sign-in. Its password is in a physical safe, and each use raises an alert.

## Scripts and Apps

- One user for each script, with rights only for its own Safes
- For apps, there are the vendor's *Credential Providers*. They get the password at run time, and can check which program asks
- Limit from which address the user can sign in

## The CyberArk Servers

PVWA, CPM and PSM sign in with a password in a *credential file*. The password changes by itself.

- Never copy this file to another server, and don't restore an old one from a backup. **Then it doesn't match any more**
- If it's broken, see [A part can't sign in](../../troubleshooting/common-issues/index.md#a-part-cannot-sign-in-to-the-vault)

## Verify

- Sign-in with MFA works. **Without the second step, it doesn't**
- Someone who isn't in a CyberArk group can't sign in
- A person who left the group can't sign in any more
- Sign-in also works on the DR Vault
- The emergency user works, and raises an alert

## See also

- [Access control](../access-control/index.md)
- [Hardening](../hardening/index.md)
