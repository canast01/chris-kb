---
tags:
  - dell
  - security
description: "How people sign in to RecoverPoint: local users, LDAP, SSH keys and Dell Support access."
---
# RecoverPoint — Authentication

<div class="kb-summary">
How people sign in: local users, LDAP, SSH keys and Dell Support access.

*Applies to: RecoverPoint 4.1 and 5.1 guides*
</div>

!!! warning "Check your exact product and version"
    There are two products: **RecoverPoint** (classic, with appliances called RPAs) and **RecoverPoint for VMs** (RP4VMs, with virtual appliances). Their steps differ. This page uses copies of the vendor's guides, **some of them old**. Nothing here was run on a real system.

```d2
direction: right
p: "Person"
rp: "RecoverPoint"
ldap: "Company directory (LDAP)"
loc: "Local users"
log: "Log server"
p -> rp: "443 or 22"
rp -> ldap: "636, encrypted"
rp -> loc: "Emergency use"
rp -> log: "Sign-ins"
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

## Two ways to sign in

| Way | Use it for |
|---|---|
| **LDAP** (your company directory) | Everyday use, with each person's own account |
| **Local users** | Emergencies, and the built-in users |

Both can be on at the same time.

## Set up LDAP

1. Check that you can still sign in with a local account. **Keep that window open**
2. Create a **read-only** directory account for RecoverPoint
3. Choose LDAP **over SSL** (port 636). Plain LDAP on 389 isn't encrypted
4. Match directory groups to RecoverPoint roles, starting with **View**
5. Test with one person before you add everyone
6. Test a wrong password, and a person with no access. **Both must fail**

## Local users

- Change every built-in password
- Turn on the **high security level** for passwords, if your version has it
- Keep one emergency account in the vault, and raise an alert when it's used

## The command line

Use SSH with your own account. RecoverPoint has an `add_ssh_key` command, so you can use a key instead of a password. Protect the key with a passphrase, and remove it when the person leaves.

`boxmgmt` opens the Installation Manager menu, **not** the CLI.

## Dell Support access

`SE` and `root` are for Dell Support. In the 4.1 guide, **remote sign-in for both is off by default**. Keep it off. Turn it on only for an open case, watch the work, and **turn it off afterwards**. The setting is **separate on each RPA**, so check them all.

## Send sign-ins to your log server

Raise an alert for:

- Any use of `admin`, `security-admin`, `boxmgmt`, `SE` or `root`
- Several failed sign-ins
- New users, or changes to roles
- Image access or failover that isn't in an approved change

## Verify

- People sign in with their own accounts
- The emergency account works **with LDAP turned off** (test it in a planned window)
- Remote sign-in for `SE` and `root` is off on **every** RPA

## See also

- [Access Control](access-control.md)
- [Hardening](hardening.md)
- [Encryption](encryption.md)
