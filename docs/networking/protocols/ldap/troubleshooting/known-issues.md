---
tags:
  - troubleshooting
  - ldap
  - networking
  - known-issues
description: "Common LDAP problems with cause and solution: certificates, signing after an upgrade, locked service accounts, missing users and slow sign-ins."
---
# LDAP — Known Issues

<div class="kb-summary">
Common LDAP problems, each with its cause and solution. For an unknown cause, start with [LDAP Troubleshooting](index.md).

*Applies to: Active Directory · OpenLDAP · Linux clients*
</div>

```d2
direction: right

w: "What changed?"
c: "Certificate renewed\nor expired"
u: "Domain controller\nupgraded or replaced"
p: "Password of the\nservice account"
o: "Users or groups\nmoved to another OU"

w -> c
w -> u
w -> p
w -> o
```

## Before you begin

- Ask what changed. Most LDAP failures start on the day of a change.
- Test on the application server itself, not on your own computer.

---

## Sign-in

| Problem | Cause | Solution |
|---|---|---|
| Everyone is refused since today | Password of the service account changed or expired | Set the new one in **all** applications that use this account |
| The service account is locked again and again | Another application still has the old password | Event 4740 names the computer |
| Fails since the change to Windows Server 2025 | Signing is required there | Change the application to 636 or Kerberos |
| Works with an empty password | The application accepts an anonymous bind | Report it to the vendor as a security problem, and block access until it's fixed |

---

## Certificate

| Problem | Cause | Solution |
|---|---|---|
| Fails after the renewal | The new certificate comes from another CA | Import that CA on the clients |
| Some applications still get the old certificate | Several certificates fit, or a connection is still open | Look at it with `openssl`, remove old ones, and restart the application |
| "Hostname mismatch" | The settings contain an IP address or an alias | Use the full name, or add the alias to the certificate |
| Fails on one domain controller only | It has no certificate | Check the enrollment on that one |

---

## Search

| Problem | Cause | Solution |
|---|---|---|
| Exactly 1,000 results | Limit for one request | [Use pages](../queries/index.md#large-results) |
| A user isn't found any more | Moved to an OU outside the base DN | Use a higher base DN, or a second one |
| A user has too few groups | `memberOf` doesn't show nested groups | [Other filter](../queries/index.md#groups-what-memberof-leaves-out) |
| `(enabled=TRUE)` finds nothing | This attribute doesn't exist | [Use `userAccountControl`](../queries/index.md#filters) |
| Sign-in takes 30 seconds or more | The first server in the list is down, or referrals are followed | Shorten the timeout, correct the list, turn referrals off |
| Linux shows old groups | SSSD cache | `sudo sss_cache -E`, then sign in again |

## See also

- [LDAP Troubleshooting](index.md)
- [Queries](../queries/index.md)
