---
tags:
  - dell
  - security
description: "How to choose PowerStore roles, review accounts, and control which hosts and users can reach storage."
---
# PowerStore — Access Control

<div class="kb-summary">
How to choose PowerStore roles, review accounts, and control which hosts and users can reach storage.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "List who needs access" {shape: rectangle}
s2: "Choose the smallest role" {shape: rectangle}
s3: "Check hosts, exports and shares" {shape: rectangle}
s4: "Get approval" {shape: rectangle}
s5: "Check access, then review it often" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

CLI names, roles and version details come from Dell's **PowerStore CLI Reference Guide 5.x
(Rev. A14)** on the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Use the Security
Configuration Guide for your version. Nothing here was run on a real array.

## Choose a Role

The 5.x CLI guide lists these roles for local users:

| ID | Role |
|---|---|
| 1 | Administrator |
| 2 | Storage Administrator |
| 3 | Operator |
| 4 | VM Administrator |
| 5 | Security Administrator |

**Don't use `StorageOperator`, `VMOperator` or `Viewer` from old pages.** They aren't in
this list. Check what each role can do in the Security Configuration Guide. **Don't guess
from its name**, and don't assume that any role is read-only.

1. Find out exactly what the person or tool needs to do.
2. Choose the role with the least access that works. Test it away from production, and
   check that it **can't** do anything it shouldn't.
3. Give every person and tool its own account, with an owner and a review date.
4. Keep passwords in an approved vault, not in commands or scripts.

## Require a Second Approval

PowerStoreOS 4.3 and later have **multiparty authorization**. It can make certain critical
actions need more than one person's approval.

1. Check which actions it covers in your version. **Don't assume it covers everything.**
2. Make sure enough trained people can approve a request, **including in an emergency**.
   One person shouldn't control more than one approver account.
3. Test requests, approvals, expiry and notifications safely before you rely on it.

## Remove an Account

!!! danger "Find out what uses an account before you remove it"
    Removing it could stop backups, monitoring, replication or emergency access. You can't
    delete the default `admin` account, or the account you're signed in with.

1. Check its owner, recent use, jobs and saved logins.
2. **If it may have been stolen, contact security straight away.** Save the evidence, and
   don't wait for a normal review.
3. Otherwise, move each job to a replacement account and test it. Make sure someone else
   still has administrator access.
4. Get approval, then use the guide for your version. Check the jobs again afterwards.

## Control Host Access

- Match every initiator to the **right physical host**. Check zoning or networks too.
- Only let hosts share a volume if their file system or cluster software supports it.
  **Otherwise, they can damage the data.**
- Keep production and test hosts apart. A volume shared by several hosts needs a clear
  reason and an owner.
- Compare **every** volume attachment with your approved list. Make sure no results are
  missing.
- If you use CHAP, follow the guides for PowerStore and the host. **Plan the change on both
  sides**, because a mistake can stop new connections.
- Before you remove access, follow the [host steps](../operations/procedures.md#add-or-remove-a-host).

## Control File Access

- Only allow the NFS hosts that need access. **Don't give a whole network write access**
  just to make it work. Check the default access too, not just the host lists.
- With `Sys` security, NFS trusts the user IDs that the client sends. Ask your security
  team if you need Kerberos.
- For SMB, check **both** share and file permissions. Use groups, and avoid giving
  `Everyone` write access.
- Test that the right users **can** get in and others **can't**. Use approved test files.

## Verify

- Every account, role, volume attachment, export and share has an owner and a reason
- Nothing was missed, and blocked users and hosts **can't** get access
- Enough approved people can still sign in and respond in an emergency
- Backups, monitoring and replication still work

---

## See also

- [Powerstore — Authentication](../authentication/)
- [Powerstore — Hardening](../hardening/)
- [Powerstore — Encryption](../encryption/)
