---
tags:
  - dell
  - security
description: "Dell VPLEX authentication: service and admin accounts, VPlexcli login, user add, LDAP/AD directory services, password-policy, and Metro and VS6 account notes, from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Authentication

<div class="kb-summary">
How people sign in to Dell VPLEX: SSH to the management server (or MMCS-A on VS6) as service, then the VPlexcli; the built-in admin and service accounts; users added with user add; directory services; and the password policy, from Dell's GeoSynchrony 6.2 SP2 CLI guide.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Authentication](../../../../../assets/storage-dell-vplex-security-authentication.svg)

## Before you begin

Facts come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). Nothing
here was run on a real system. Dell's **VPLEX Security Configuration Guide** is the full reference (including the
default passwords and role names); this page hasn't checked it.

## How Sign-In Works

1. SSH (port 22) to the **management server** (VS2) or **MMCS-A** (VS6).
2. Sign in as **service** (or another account an administrator created).
3. Type `vplexcli`. Starting VPlexcli no longer asks for a user name and password.

Dell's guide says to check that no automated script passes user names or passwords to VPlexcli.

## Built-In Accounts

| Account | What Dell's guide says |
|---|---|
| `service` | The service user; the only account with shell access under role-based access. Its password is changed during EZ-Setup and must be given to Dell service |
| `admin` | Manages user accounts. Its password must be reset the first time it's used |

Neither can be removed. Other users have no shell; their SCP access is limited to `/diag/share/in` and
`/diag/share/out`.

## Local Users

```text
VPlexcli:/> user list
VPlexcli:/> user add -u <username> -r <rolename>
VPlexcli:/> user passwd -u <username>
VPlexcli:/> user reset -u <username>
VPlexcli:/> user remove -u <username>
```

The commands prompt for passwords. In a **Metro**, accounts aren't copied between the two management servers. On
**VS6**, `security configure-mmcs-users` syncs the service password to the peer MMCS.

## Directory Services (LDAP or AD)

`configuration configure-auth-service` sets up an LDAP or Active Directory server to authenticate VPLEX users.
`authentication directory-service show` shows the setup, and `authentication directory-service unconfigure` removes
it. Dell's guide notes that password policies don't apply to LDAP users.

## Password Policy

`password-policy` lists and sets the password rules: minimum length, minimum and maximum age, the expiry warning, the
grace period after expiry, and no reuse of the last 20 passwords. Dell's guide says the inactive-days rule doesn't
apply to the admin account, so admin can't be locked out.

## Good Practice

- Give each person their own account; don't share `admin` or `service`
- Keep the admin and service passwords in a password vault, and change them when staff leave
- Use directory accounts where you can, and review `user list` on each management server
- Don't change SSH settings on the management server yourself; ask Dell which settings are supported

## Verify

- `user list` shows only expected accounts on each management server
- A new user can sign in and is limited as expected
- `authentication directory-service show` matches your directory setup

---

## See also

- [Vplex — Access Control](../access-control/)
- [Vplex — Hardening](../hardening/)
- [Vplex — Encryption](../encryption/)
