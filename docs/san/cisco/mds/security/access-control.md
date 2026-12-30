---
tags:
  - san
  - security
description: "Roles on Cisco MDS switches: what network-admin, network-operator and server-admin may do, and how to limit a person to some VSANs."
---
# Cisco MDS — Access Control

<div class="kb-summary">
What people may do after they log in.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
p: "Person"
r: "Role"
u: "Rules:\nwhich commands"
v: "VSAN policy:\nwhich VSANs"
p -> r
r -> u
r -> v
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** `network-admin`
- **Changes:** a wrong role stops people from working, but storage traffic goes on
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own

## Built-In Roles

| Role | What it may do | Give it to |
|---|---|---|
| `network-admin` | Everything | Few people |
| `network-operator` | Read, **except** the running and startup configuration. **The default** for new accounts | Monitoring, service desk |
| `server-admin` | Read everything, and **install software** | Rarely. It isn't a read-only role |

You can't change these. You can make up to **64** of your own.

```text
show role
show user-account
```

## A Role for Zones

This role may read, and change zones and aliases in VSAN 10 to 19:

```text
configure terminal
role name san-zoning
  description Zones in fabric A
  rule 1 permit show
  rule 2 permit config feature zone
  rule 3 permit config feature zoneset
  rule 4 permit config feature device-alias
  rule 5 permit exec feature copy
  vsan policy deny
    permit vsan 10-19
end
show role name san-zoning
```

- A rule allows or denies one type: `show`, `config`, `clear`, `exec` or `debug`, for one feature or for all
- `vsan policy deny` blocks all VSANs. `permit vsan` opens some again. Cisco's older guides say that this needs the Enterprise license
- Rule 5 lets the person save. It also allows other `copy` commands
- **Names of features can differ.** Type `?` after `feature`, and test the role with a test account

**Aliases aren't limited by VSAN.** Someone with this role can change an alias that other VSANs use.

## A Role for Backups

```text
configure terminal
role name backup-read
  rule 1 permit show
end
```

`network-operator` can't read the settings, and `network-admin` is far too much. **This role can read password hashes**, so protect the account.

## Give a Role to a Person

```text
configure terminal
username <name> role san-zoning
no username <name> role network-operator
end
show user-account <name>
```

**With several roles, a person can do what any of them allows.** So take away the old one. For accounts on a sign-in server, set the role [there](authentication.md#the-role-comes-from-the-server).

## The Same Roles on Every Switch

Roles belong to one switch. Cisco can share them through the fabric, or you can send the same commands to every switch. More: [Users and roles](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_users_and_common_roles.html).

## Who Did What

```text
show accounting log
show users
```

Send this record to another system. Someone with `network-admin` can delete it on the switch.

## Zones Are Access Control Too

Zones decide which server reaches which storage. The array then decides which disks it gets. **You need both.** Someone who can change zones and the array can reach any disk, so give these rights to different people if you can.

## Check Every Three Months

- [ ] Does each account belong to someone who still needs it?
- [ ] Who has `network-admin`, and why?
- [ ] Do the tools have only the rights that they need?
- [ ] Are the roles the same on all switches?

## Verify

- Log in with a test account. What it needs works, and `reload` is refused
- A zone in VSAN 10 works, and one in VSAN 20 is refused
- The backup account can run `show running-config`, but it can't change anything

## See also

- [Authentication](authentication.md)
- [Hardening](hardening.md)
- [Procedures](../operations/procedures.md)
