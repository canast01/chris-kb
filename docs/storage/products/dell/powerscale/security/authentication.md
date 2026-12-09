---
tags:
  - dell
  - security
description: "Dell PowerScale OneFS authentication: Active Directory, LDAP, local provider, access zones, Duo MFA and password policy, with isi commands from Dell's OneFS 9.13 guides."
---
# PowerScale — Authentication

<div class="kb-summary">
How PowerScale (OneFS 9.13) authenticates administrators and clients: Active Directory, LDAP, the local provider, access zones, Duo multifactor sign-in for SSH, and the read-only isi commands to check them, from Dell's OneFS guides.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Authentication](../../../../../assets/storage-dell-powerscale-security-authentication.svg)

## Before you begin

<!-- b1-ps -->
Commands come from Dell's **PowerScale OneFS 9.13 CLI Command Reference** and **Administration Guide**. Nothing was run
on a real cluster. Changing an authentication provider can stop users signing in: use an approved change.

## Authentication Providers

Each access zone uses one or more providers to authenticate users:

| Provider | Commands to check it |
|---|---|
| Active Directory | `isi auth ads list`, `isi auth ads view <domain>`, `isi auth ads spn check <domain>` |
| LDAP | `isi auth ldap list` |
| Local users and groups | `isi auth local list`, `isi auth users list --provider <provider>` |

Show the state of every provider with `isi auth status`, and the zones with `isi zone zones list`.

## Join Active Directory

The command reference gives the syntax `isi auth ads create <domain> <user>`. It asks for the password, so leave it
off the command line. Joining a domain changes how users sign in, so follow Dell's guide and your change process.

## LDAP Over TLS

LDAP providers take server URIs (`--server-uris`). Use `ldaps://` URIs where your directory supports them, and don't
set `--ignore-tls-errors`.

## Check a User

```text
isi auth users view <user> --zone <zone> --show-groups
isi auth mapping token <user> --zone <zone>
```

The token shows the user's UID, SID and groups as OneFS sees them, which is the first check when access is wrong.

## Local Password and Lockout Policy

The local provider has password and lockout settings, for example `--min-password-length`, `--lockout-threshold`,
`--lockout-duration` and `--max-password-age` on `isi auth local modify`. View them with
`isi auth local view <provider>`.

## Multifactor Sign-in

OneFS supports Duo for SSH sign-in: see `isi auth duo modify` in the command reference and Dell's Security
Configuration Guide.

## Verify

- `isi auth status` shows every provider online
- Test users from each zone can sign in and get the expected token

---

## See also

- [Powerscale — Access Control](../access-control/)
- [Powerscale — Hardening](../hardening/)
- [Powerscale — Encryption](../encryption/)
