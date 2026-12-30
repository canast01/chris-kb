---
tags:
  - security
  - ldap-integration
description: "Windows changes and security updates that affect applications using LDAP with Active Directory, with dates and what to do."
---
# LDAP Integration — Changes to Know About

<div class="kb-summary">
LDAP has no release notes of its own. This page lists the Windows changes that can affect applications using it.

*Applies to: Active Directory on Windows Server 2016 and later*
</div>

## Before you begin

This isn't a full list. Check Microsoft's pages, linked below, before you plan a change.

## The Changes

| Date | What changed | What to do |
|---|---|---|
| March 2020 | New policy and events for LDAP channel binding, which ties a sign-in to its encrypted connection. The defaults didn't change | Look for events 3039 to 3041 before you require it |
| August 2023 to January 2024 | More events (3074 and 3075) that show clients without channel binding. First for Windows Server 2022, then 2019 | Use them to find old clients |
| Windows 11 24H2 | Windows encrypts its own LDAP connections by default | Normally nothing |
| Windows Server 2025 | **New** Active Directory installations require LDAP signing. They refuse a name and password sent over plain LDAP | Move applications to LDAPS before you install it |
| December 10, 2024 | Critical security update for LDAP in Windows, CVE-2024-49112. It affects clients and servers. CVE-2024-49113 was fixed on the same day | Check that all domain controllers and servers have this update or a later one |

## Upgrading to Windows Server 2025

- If you already set a policy for LDAP signing, the upgrade keeps it
- If you never set one, Windows Server 2025 requires signing
- So look for event **2887** on your domain controllers first. It counts the sign-ins that would be refused. [How to find the applications](operations/index.md#fix-sign-in-problems)

```d2
direction: down
a: "Look for event 2887\non the domain controllers"
b: "Is it there?" {shape: diamond}
c: "Turn on the logging for event 2889\nto find the applications"
d: "Move them to LDAPS"
e: "Ready to upgrade"
a -> b
b -> c: yes
c -> d
d -> a: check again
b -> e: "no, for some weeks"
```

## See also

- [LDAP Integration](index.md)
- [LDAP Integration Procedures](operations/index.md)
- [Microsoft: LDAP signing](https://learn.microsoft.com/windows-server/identity/ad-ds/ldap-signing)
- [Microsoft: LDAP channel binding](https://learn.microsoft.com/windows-server/identity/ad-ds/ldap-channel-binding)
- [Microsoft: CVE-2024-49112](https://msrc.microsoft.com/update-guide/en-US/vulnerability/CVE-2024-49112)
