---
tags:
  - netapp
  - security
search:
  boost: 1.5
description: "How people, scripts and users sign in to ONTAP: SSH keys, two factors, Active Directory, SAML, LDAP and Kerberos for NFS."
---
# ONTAP — Authentication

<div class="kb-summary">
How admins, scripts and users sign in, and how to set up each way without locking yourself out.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
direction: right
a: "Admin with SSH:\nkey + second factor"
w: "Admin in the browser:\nSAML with MFA"
s: "Script with the API:\ncertificate"
u: "User who opens files:\nActive Directory or LDAP"
r: "ONTAP role:\nwhich commands?"
f: "File rights:\nwhich files?"
a -> r
w -> r
s -> r
u -> f
```

## Before you begin

- **Access:** the `admin` role on the cluster
- **Way back:** keep one admin session open, and test every change from a **second** window. Make sure you can reach the Service Processor too
- **Test:** try it on a test system first, and get approval for the real one

## Accounts That Exist Already

| Account | For | Do this |
|---|---|---|
| `admin` | The whole cluster | Keep it for emergencies. Password in the safe |
| `diag` | Support work on a node | [Lock it](hardening.md#accounts) |
| `autosupport` | Messages to NetApp | Leave it |

Show all: `security login show`.

## Two Factors for SSH

A key **and** a password, for a named person:

```bash
# 1. The public key. Never paste a private one
security login publickey create -username anna -index 0 -publickey "ssh-ed25519 AAAA... anna@laptop"
# 2. The account. It asks for the password
security login create -user-or-group-name anna -application ssh -authentication-method publickey -second-authentication-method password -role admin
```

Now sign in as this person from a **new** window, before you change `admin`.

- **Code from a phone app:** use `totp` as the second method, since 9.13.1
- **Do you use FIPS?** Then the key must be `ecdsa-sha2-nistp256`
- **Change a key:** add the new one with `-index 1`, test it, then delete index 0

Source: [Two factors for SSH](https://docs.netapp.com/us-en/ontap/authentication/setup-ssh-multifactor-authentication-task.html).

## Active Directory for Admins

ONTAP asks Active Directory **through an SVM with SMB**. Without this "tunnel", the sign-in fails.

```bash
security login domain-tunnel create -vserver <smb-svm>
# A group. Write one backslash in front of the group name
security login create -user-or-group-name <DOMAIN>\<group> -application ssh -authentication-method domain -role admin
security login show -authentication-method domain
```

- The clocks may differ by 5 minutes at most
- If this SVM stops, these admins **can't sign in**. Keep a local account
- Groups can't use SSH keys

## Single Sign-On for the Browser

!!! danger "After this, local users can't open System Manager"
    Only accounts that are set up for SAML can. SSH still works. Before you start, test that you reach the **Service Processor console**. You need it to turn SAML off if something is wrong.

Works with Microsoft Entra ID (since 9.17.1), AD FS, Cisco Duo and Shibboleth.

```bash
# 1. Connect to the identity provider. This restarts the web server
security saml-sp create -idp-uri <metadata-url> -sp-host <cluster-fqdn>
```

2. ONTAP shows an address with its own data. Enter that at the identity provider. With **Entra ID**, this step comes first.
3. Give each person a SAML login, then turn it on:

```bash
security login create -user-or-group-name <user> -application http -authentication-method saml -role admin
security saml-sp modify -is-enabled true
```

**Way back,** on the Service Processor console: `security saml-sp modify -is-enabled false`.

Source: [SAML](https://docs.netapp.com/us-en/ontap/system-admin/configure-saml-authentication-task.html). For the other side, see [SAML Configuration](../../../../../security/saml-configuration/index.md).

## SMB: Join the Domain

```bash
# It asks for an account that may add computers to this OU
vserver cifs create -vserver <svm> -cifs-server <name> -domain <domain.example> -ou "OU=Storage"
vserver cifs domain discovered-servers show -vserver <svm>
```

**Good:** your domain controllers are listed with the status `OK`.

## LDAP for NFS Users

LDAP tells ONTAP which name belongs to a user number. This example uses Active Directory:

```bash
# The password is asked afterwards
vserver services name-service ldap client create -vserver <svm> -client-config ad-ldap -ad-domain <domain.example> -base-dn "DC=domain,DC=example" -schema AD-IDMU -bind-dn <ldap-account> -use-start-tls true
vserver services name-service ldap client modify-bind-password -vserver <svm> -client-config ad-ldap
vserver services name-service ldap create -vserver <svm> -client-config ad-ldap
vserver services name-service ldap check -vserver <svm>
```

Then set the order. `files` stays first, so that `root` works without LDAP:

```bash
vserver services name-service ns-switch modify -vserver <svm> -database passwd -sources files,ldap
vserver services name-service ns-switch modify -vserver <svm> -database group -sources files,ldap
```

More: [LDAP Integration](../../../../../security/ldap-integration/index.md).

## Kerberos for NFS

| Flavor | Proves who you are | Detects changes | Encrypts |
|---|---|---|---|
| `krb5` | Yes | No | No |
| `krb5i` | Yes | Yes | No |
| `krb5p` | Yes | Yes | **Yes** |

```bash
vserver nfs kerberos realm create -vserver <svm> -realm <REALM> -kdc-vendor Microsoft -kdc-ip <dc-ip> -adserver-name <dc-name> -adserver-ip <dc-ip>
vserver nfs kerberos interface enable -vserver <svm> -lif <lif> -spn nfs/<lif-fqdn>@<REALM>
```

Then add an export rule with `krb5p` **next to** the old one. Remove the old rule only when every client has changed. Otherwise they lose access at once.

## SNMP

Use version 3 only: [SNMP on the hardening page](hardening.md#snmp).

## Verify

- [ ] You can sign in from a new window, in every way you changed
- [ ] The emergency account works, and its password is in the safe
- [ ] `security login show` lists nobody who has left
- [ ] Users can open their files

## See also

- [ONTAP — Hardening](hardening.md)
- [ONTAP — Access Control](access-control.md)
- [ONTAP — Encryption](encryption.md)
