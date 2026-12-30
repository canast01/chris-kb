---
tags:
  - operations
  - security
description: "Connect applications to Active Directory over LDAPS: test the connection, create the service account, set up vCenter and Aria Operations, and change the password safely."
---
# LDAP Integration — Procedures

<div class="kb-summary">
How to connect applications to Active Directory over LDAPS, and how to change the service account password without an outage.

*Applies to: Active Directory on Windows Server 2016 and later, vCenter Server 8.0, and VMware Aria Operations 8.18*
</div>

## Before you begin

- **Access:** rights to create accounts in Active Directory, and an administrator account in the application
- **Keep a way in:** have a working local administrator account in each application before you change its sign-in
- **Use LDAPS:** plain LDAP on port 389 can show the password on the network
- **Never put a password in a command.** It stays in the history. The commands here ask for it instead

## How It Fits Together

```d2
direction: down
u: "User signs in to the application"
a: "Application\n(vCenter, Aria Operations)"
d1: "Primary domain controller\nLDAPS, port 636"
d2: "Secondary domain controller\nLDAPS, port 636"
r: "Role in the application\ngiven to an AD group"
u -> a: name and password
a -> d1: "service account finds the user,\nthen the password is checked"
a -> d2: if the first one is down
a -> r: group membership decides the role
```

## Test the Connection

Do this from the application server, before you set up anything.

On Windows:

```powershell
Test-NetConnection -ComputerName dc01.corp.example.com -Port 636
```

On Linux:

```bash
# Which certificate does the domain controller show, and until when is it valid?
openssl s_client -connect dc01.corp.example.com:636 -servername dc01.corp.example.com </dev/null 2>/dev/null |
  openssl x509 -noout -subject -issuer -dates -ext subjectAltName

# Sign in and look up one user. -W asks for the password
ldapsearch -x -H ldaps://dc01.corp.example.com:636 \
  -D "svc-app-ldap@corp.example.com" -W \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" dn mail
```

The server name you use must be in the certificate's Subject Alternative Name. Test the second domain controller in the same way.

## Create the Service Account

Use one account for each application. If you share one, a wrong password in one application can lock out all of them.

```powershell
$pw = Read-Host -Prompt 'Password from the vault' -AsSecureString
New-ADUser -Name 'svc-app-ldap' -SamAccountName 'svc-app-ldap' `
  -UserPrincipalName 'svc-app-ldap@corp.example.com' `
  -Path 'OU=Service Accounts,DC=corp,DC=example,DC=com' `
  -AccountPassword $pw -Enabled $true
```

**Rights:** in a default Active Directory, every signed-in account can already read users and groups, so you normally add nothing. Test with `ldapsearch` first.

!!! danger "Don't add it to an admin or domain controller group"
    Never use groups such as Domain Admins or Read-only Domain Controllers to give read access. The second one is for domain controllers, not for service accounts.

Only if your directory is locked down and the test finds nothing, give read rights on the one OU that is needed. This changes permissions, so get the AD team's approval:

```powershell
# /I:T applies it to the OU and everything in it
# LC = list what is inside, RP = read properties
dsacls "OU=Staff,DC=corp,DC=example,DC=com" /I:T /G "CORP\svc-app-ldap:LCRP"
```

Then:

1. Use Group Policy to deny this account local and remote desktop sign-in.
2. Store the password in the vault, and record the owner and the application.
3. Follow your password policy. If the password expires, the application stops signing people in, so set a reminder well before that date.

## Add Active Directory to vCenter

1. Export the certificate of **each** domain controller you will use. vCenter wants the domain controller's own certificate here, not the root CA certificate.
2. Sign in to the vSphere Client as `administrator@vsphere.local`.
3. Go to **Administration > Single Sign On > Configuration**. Under **Identity Provider**, open **Identity Sources** and click **Add**.
4. Choose **Active Directory over LDAP** and fill in:

| Field | Example |
|---|---|
| Base DN for users | `OU=Staff,DC=corp,DC=example,DC=com` |
| Base DN for groups | `OU=Groups,DC=corp,DC=example,DC=com` |
| Domain name | `corp.example.com` |
| Domain alias | `CORP` |
| Username | `svc-vcenter-ldap@corp.example.com` |
| Primary server URL | `ldaps://dc01.corp.example.com:636` |
| Secondary server URL | `ldaps://dc02.corp.example.com:636` |
| Certificates (for LDAPS) | The certificates from step 1 |

5. Click **Add**.
6. Give a role to an AD **group**, on the smallest part of the inventory that is enough. Avoid global permissions for a test.
7. Sign in as a member of that group in a private browser window.

If the primary domain controller is down, sign-in can be slow or fail. Broadcom says the second one might not take over automatically, so test it.

!!! warning "Watch the certificate dates"
    When a domain controller gets a new certificate, vCenter still trusts the old one and AD users can't sign in. Plan the change on both sides together. Broadcom's steps are in [KB 371578](https://knowledge.broadcom.com/external/article/371578).

Do you want MFA? LDAP can't do that. See [MFA for vCenter](../../mfa/operations/index.md#mfa-for-vcenter).

## Add Active Directory to Aria Operations

1. Go to **Administration > Control Panel > Authentication Sources** and click **Add**.
2. Set **Source Type** to **Active Directory**.
3. Choose the **Integration Mode**. **Basic** finds the server from the domain name. With **Advanced**, you enter the host, port and Base DN yourself.
4. Turn on **Use SSL/TLS** (port 636), and enter the service account and its password.
5. Click **Test**. Compare the certificate thumbprint with the real one **before** you accept it.
6. Save. Then go to **Administration > Control Panel > Access Control > User Groups**, choose **Import from source**, and give the group a role.
7. Sign in as a member of that group.

## Change the Service Account Password

If you change the password in Active Directory first, every application still using the old one stops working. It also keeps trying, which can lock the account. The safe way is to use **two accounts** and switch between them:

```d2
direction: down
a: "1. Set a new password on account B,\nwhich isn't in use"
b: "2. Test account B with ldapsearch"
c: "3. Switch the application to account B"
d: "4. Test a real sign-in"
e: "Does it work?" {shape: diamond}
f: "Switch back to account A.\nIt still works"
g: "5. Check nothing uses account A,\nthen change its password too"
a -> b
b -> c
c -> d
d -> e
e -> f: no
e -> g: yes
```

To set the password:

```powershell
$pw = Read-Host -Prompt 'New password from the vault' -AsSecureString
Set-ADAccountPassword -Identity svc-app-ldap-b -Reset -NewPassword $pw
```

**Only one account?** Then plan a short outage. List every application that uses it, keep their administrators ready, change Active Directory, then update each application straight away.

## Fix Sign-in Problems

1. Write down the exact error. For LDAP error 49, look up the `data` code in [LDAP Errors](../../troubleshooting/authentication-failures/index.md#ldap-errors). For example, `52e` is a wrong name or password, and `533` is a disabled account.
2. Check the service account:

```powershell
Get-ADUser svc-app-ldap -Properties LockedOut, PasswordExpired, PasswordLastSet |
  Select-Object Enabled, LockedOut, PasswordExpired, PasswordLastSet
```

3. Run the [connection test](#test-the-connection) again, and look at the certificate dates.
4. Read the application's log. On vCenter:

| Log | Shows |
|---|---|
| `/var/log/vmware/sso/websso.log` | Sign-ins from the browser |
| `/var/log/vmware/sso/vmware-identity-sts.log` | Sign-ins through the API |
| `/var/log/vmware/sso/ssoAdminServer.log` | Identity source and certificate problems |

**Which applications still use plain LDAP?** Domain controllers write event 2887 to the Directory Service log once a day if there were any. To see each one (event 2889), Microsoft describes a logging setting called *16 LDAP Interface Events*, set to 2. Set it back to 0 afterwards. New Windows Server 2025 domains refuse such sign-ins by default.

## Verify

- [ ] An AD user in the right group can sign in and has the right role
- [ ] An AD user who isn't in the group can't get in
- [ ] Sign-in works with each domain controller
- [ ] The local administrator account still works
- [ ] Certificate and password dates have a reminder and an owner

## See also

- [LDAP Integration](../index.md)
- [LDAP Integration FAQ](faq.md)
- [Authentication Failures](../../troubleshooting/authentication-failures/index.md)
- [Broadcom: identity source settings](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/active-directory-ldap-server-identity-source-settings.html)
- [Microsoft: LDAP signing](https://learn.microsoft.com/windows-server/identity/ad-ds/ldap-signing)
