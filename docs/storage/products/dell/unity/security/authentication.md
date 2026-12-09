---
tags:
  - dell
  - security
description: "Unity XT authentication with read-only uemcli checks: local and LDAP management accounts, NAS server AD, Kerberos and LDAP, iSCSI CHAP and sign-in logging."
---
# Unity — Authentication

<div class="kb-summary">
How people, NAS clients and hosts sign in to Unity XT, with read-only checks from Dell's Unisphere CLI guide: local and LDAP accounts for management, NAS server Active Directory, Kerberos and LDAP, iSCSI CHAP, logging of sign-ins, and where the REST API is documented.

*Applies to: Unity XT*
</div>

![Unity — Authentication](../../../../../assets/storage-dell-unity-security-authentication.svg)

## Before you begin

Commands and options come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September 2026).
Recommendations are general security advice. Nothing here was run on a real array.

- **Access:** the **Operator** role (view only) is enough for the checks. Changes need an administrator or security
  administrator account and an approved change
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](../operations/cli-reference.md#connect-safely)
- **Never type a password in a command.** Every command that sets a password or secret has a `...Secure` form that
  prompts for it, such as `-passwdSecure`, `-bindPasswdSecure` or `-secretSecure`

## Authentication Overview

| Who signs in | To what | How (Dell's guide) | Check (after `uemcli <switches>`) |
|---|---|---|---|
| Administrators and operators | Unisphere, Unisphere CLI, REST API | Local accounts, or LDAP users and groups | `/user/account show`, `/net/ldap show` |
| SMB clients | NAS server | NAS server joined to an Active Directory domain | `/net/nas/cifs show` |
| NFS clients | NAS server | Share security `sys`, or Kerberos (`krb5`, `krb5i`, `krb5p`) | `/net/nas/kerberos show`, `/stor/prov/fs/nfs show -detail` |
| NFS user and group IDs | NAS server | LDAP for the NAS server | `/net/nas/ldap show` |
| iSCSI hosts | iSCSI targets | CHAP (one-way or mutual) | `/net/iscsi/config show`, `/remote/iscsi/chap show` |

## Management Sign-in: Local and LDAP Accounts

```text
uemcli <switches> /user/account show    # each account: Type (local, LDAP user, LDAP group) and Role
uemcli <switches> /net/ldap show        # directory settings for management sign-in
```

- An account's type is `local`, `ldapuser` or `ldapgroup`. Giving an **LDAP group** a role lets everyone in that
  group sign in with that role. The role is one of `administrator`, `storageadmin`, `operator` (view only),
  `securityadministrator` or `vmadmin`
- LDAP names are case-sensitive: use the same case as in the directory, without the domain name
- Use **LDAPS** (`-protocol ldaps` with the CA certificate) so directory passwords aren't sent in clear text, and a
  dedicated bind account with only the rights it needs
- When you sign in with `uemcli`, local accounts use the `Local/<user>` form

Dell's password rules for local accounts: 8–64 characters, no spaces, at least one upper case letter, one lower case
letter and a number, no `'` or `&`, and none of the last three passwords. STIG systems can set stricter rules; see
[Hardening](hardening.md#password-and-lockout-settings).

## NAS Server: Active Directory

```text
uemcli <switches> /net/nas/cifs show      # SMB servers: domain, NetBIOS name
uemcli <switches> /net/dns/config show    # DNS used to find domain controllers
uemcli <switches> /net/ntp/server show    # time source
uemcli <switches> /sys/time show          # array time
```

Before a NAS server joins a domain, check that its DNS finds the domain controllers and that the array, clients and
domain controllers use the same time source (Kerberos allows 5 minutes of difference by default). Joining or leaving a
domain (`/net/nas/cifs create` or `set` with `-domain`) is a change. Use the `-passwdSecure` form for the domain
account's password.

## NAS Server: NFS with Kerberos

```text
uemcli <switches> /net/nas/kerberos show            # Kerberos realm and KDC settings per NAS server
uemcli <switches> /stor/prov/fs/nfs show -detail    # each share's Minimum security
```

A share's **Minimum security** is `sys` (no Kerberos), `krb5` (authentication), `krb5i` (adds integrity) or `krb5p`
(adds encryption). Raising it is a change: clients that can't use that level can't mount the share.

## NAS Server: LDAP for NFS IDs

```text
uemcli <switches> /net/nas/ldap show    # LDAP servers, protocol (ldap or ldaps) and certificate checking
```

Use `ldaps` with certificate checking turned on (`-verifyCert yes`) where your directory supports it.

## iSCSI CHAP

```text
uemcli <switches> /net/iscsi/config show        # CHAP required = yes or no
uemcli <switches> /remote/iscsi/chap show       # one-way CHAP accounts for hosts
uemcli <switches> /net/iscsi/reversechap show   # reverse (mutual) CHAP
```

CHAP checks identity only; it doesn't encrypt iSCSI traffic. See [Encryption](encryption.md#iscsi-chap-authentication).

## Logging Sign-ins

Unity sends **user**, **audit** and **authentication** messages to a remote log server when remote logging is set up:

```text
uemcli <switches> /sys/rlog show    # Enabled, Host, Port, Protocol, Facility, Category, Severity
```

Make sure the category includes `audit` and `authentication` (the default is `all`), and keep the logs as long as your
policy says. Alerts are in `/event/alert/hist show` and the event log in `/event/log show`.

## REST API

The Unisphere Management REST API uses the same accounts and roles as Unisphere. Its sign-in, session and request
details are in Dell's **Unisphere Management REST API** guides for your OE version; they're not covered here.
For scripts, use an account with the **operator** role where it only needs to read, check the array's certificate
(never turn certificate checking off), and keep the password out of the command line and the script.

## Verify

- `/user/account show` lists only named accounts with the roles you expect
- Directory sign-in (management and NAS) uses LDAPS or Kerberos, as your policy says
- Remote logging sends `audit` and `authentication` messages to your log server
- No password was typed on a command line

---

## See also

- [Unity — Access Control](../access-control/)
- [Unity — Hardening](../hardening/)
- [Unity — Encryption](../encryption/)
