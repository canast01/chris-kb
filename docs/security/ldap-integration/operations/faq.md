---
tags:
  - ldap-integration
  - faq
  - operations
description: "Short answers about LDAP error 49, slow sign-in, missing users, nested groups, moving to a new server, and restoring deleted objects."
---
# LDAP Integration — FAQ

<div class="kb-summary">
Short answers to common questions about connecting applications to Active Directory.

*Applies to: Active Directory on Windows Server 2016 and later. The backup answer also covers OpenLDAP*
</div>

## Where to Start

```d2
direction: down
a: "Who can't sign in?" {shape: diamond}
b: "Everyone"
c: "One user"
d: "Check the service account,\nthe server and its certificate"
e: "Read the data code after error 49"
f: "Signs in, but has no role"
g: "Check the groups"
a -> b
a -> c
a -> f
b -> d
c -> e
f -> g
```

## Errors

### What does error 49 mean?

The sign-in to the directory was refused. That isn't always a wrong password. The text after it has a `data` code that tells you why, for example `52e` (wrong name or password), `533` (disabled) or `775` (locked). The full list is in [LDAP Errors](../../troubleshooting/authentication-failures/index.md#ldap-errors).

Read the code **before** you reset the password. A reset breaks every other application that uses the same account.

### Everyone is locked out of the application. Where do I start?

1. Sign in with the local administrator account.
2. Check the service account: is it locked, disabled or expired?
3. Run the [connection test](index.md#test-the-connection), and look at the certificate's end date.

If one user has the problem and others don't, look at that user's account instead.

### Sign-in is slow. What should I check?

- **One server is down.** The application may wait for it each time before it tries the second one
- **The search is too wide.** Use the OU that holds your users, not the whole domain
- **Nested groups.** Looking up groups inside groups is more work for the domain controller
- **The network.** Use a domain controller close to the application

`sAMAccountName` and `mail` already have an index in Active Directory, so you don't need to add one.

## Users and Groups

### Nested groups

A user is in group B, and group B is in group A. Many applications don't see that the user is in A, unless you turn on an option for nested groups. To check what Active Directory says:

```bash
# Is jsmith in App-Admins, directly or through another group?
ldapsearch -x -H ldaps://dc01.corp.example.com:636 \
  -D "svc-app-ldap@corp.example.com" -W \
  -b "CN=John Smith,OU=Staff,DC=corp,DC=example,DC=com" -s base \
  "(memberOf:1.2.840.113556.1.4.1941:=CN=App-Admins,OU=Groups,DC=corp,DC=example,DC=com)" dn
```

If the user's DN comes back, the answer is yes. The simplest fix is often to add the user straight to the group that has the role.

### Some users are missing. Why?

- They are outside the user search base
- The application stops at 1,000 results. Turn on paging
- They are disabled, and the application filters those out
- The application needs an email address and `mail` is empty

### Why can't I give a role to Domain Users?

It's normally the user's **primary group**, and `member` and `memberOf` don't show that one. Make a separate group for the application.

## Changes

### How do I move to a new domain controller?

1. Test the new one from the application server.
2. If the application needs its certificate, as vCenter does, import that first.
3. Set the new one as the **secondary** server, and test with it.
4. Make it the primary server. Keep the old one as secondary for a few days.
5. Before you remove the old one, check that no application still uses it.

Don't just point the old DNS name to the new server. The name won't be in the new server's certificate, so LDAPS fails.

### Is LDAP signing the same as LDAPS?

No. Signing stops others from **changing** messages, but they can still read them. It doesn't protect an application that sends a name and password over plain LDAP. LDAPS encrypts everything.

## Backup

### What should I back up?

- **Active Directory:** a system state backup of domain controllers, on the schedule in your backup policy
- **OpenLDAP:** export the data with `slapcat`, and also keep the configuration (`slapcat -n 0`). The files contain password hashes, so protect them
- **The application:** write down its LDAP settings, without the password

### Can I restore one deleted user?

**Active Directory:** yes, if the AD Recycle Bin was turned on **before** the user was deleted. It's off by default, and once on it can't be turned off. The user gets the group memberships back.

```powershell
# Look first. Continue only if this shows exactly the one you want
Get-ADObject -Filter 'sAMAccountName -eq "jsmith" -and isDeleted -eq $true' -IncludeDeletedObjects -Properties lastKnownParent

# Then restore it with the ObjectGUID from the first command
Restore-ADObject -Identity '<ObjectGUID>'
```

**OpenLDAP:** take the entry from your last export and add it again with `ldapadd`.

## See also

- [LDAP Integration](../index.md)
- [LDAP Integration Procedures](index.md)
- [Authentication Failures](../../troubleshooting/authentication-failures/index.md)
- [Microsoft: Active Directory Recycle Bin](https://learn.microsoft.com/windows-server/identity/ad-ds/get-started/adac/active-directory-recycle-bin)
