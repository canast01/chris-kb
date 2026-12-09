---
tags:
  - dell
  - security
description: "Dell PowerMax authentication: Solutions Enabler user ID types, symauth user authorization and enforcement modes, from Dell's SE 10.5 guide."
---
# PowerMax — Authentication

<div class="kb-summary">
How Dell PowerMax identifies and authorizes users through Solutions Enabler: user ID formats (LDAP, Unisphere, Windows domain, host), user authorization rules managed with symauth, and the enforce or advise modes, from Dell's Solutions Enabler 10.5 guide.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — Authentication](../../../../../assets/storage-dell-powermax-security-authentication.svg)

## Before you begin

<!-- b1-pm2 -->
Facts come from the "User and Group Authorization" chapter of Dell's **Solutions Enabler 10.5 Array Controls and
Management CLI User Guide**; for full `symauth` syntax it points to the Solutions Enabler SYMCLI Command Reference.
Changing authorization rules needs the SecurityAdmin or Admin role.

## How Users Are Identified

Users are identified as `Type:Qualifier\UserName` (or a group name). The name can be up to 32 characters.

| Type | Authenticated by | Example from the guide |
|---|---|---|
| `L` | LDAP (used only with Unisphere) | `L:danube.com\Finance` |
| `C` | The Unisphere server (used only with Unisphere) | `C:Boston\Legal` |
| `D` | A Windows domain | `D:sales\putman` |
| `H` | A local login on a host | `H:jupiter\mason` |

An asterisk as the domain or host part is ignored, so `D:*\user` matches that user in any domain.

## User Authorization

User authorization is configured **separately on each array**. A rule grants one or more roles (up to four per user
or group) to the whole array or, for some roles, to matching storage groups. See
[Access Control](access-control.md) for the roles.

```text
symauth -sid <SymmID> list
symauth -sid <SymmID> list -users -by_user
symauth -sid <SymmID> list -roles
```

## Enforcement

From the guide: once authorization is enabled, a failed check either fails the operation or only logs a warning:

| Mode | Effect |
|---|---|
| `enforce` (default) | The operation fails when authorization is denied |
| `advise` | The operation goes ahead and a warning is written to the Solutions Enabler log; useful for testing role mappings |

```text
symauth -sid <SymmID> set enforcement <advise | enforce>
```

Use `advise` only for a short test, then return to `enforce`.

## Verify

- `symauth -sid <SymmID> list` shows the rules you expect
- A test user with only the Monitor role can read but not change the array

---

## See also

- [Powermax — Access Control](../access-control/)
- [Powermax — Hardening](../hardening/)
- [Powermax — Encryption](../encryption/)
