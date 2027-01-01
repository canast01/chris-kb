---
description: "FlashArray access control: roles, group mapping, API tokens and auditing, from Everpure's public documentation."
tags:
  - pure
  - security

---
# FlashArray — Access Control

<div class="kb-summary">
FlashArray access control: four built-in roles (readonly, ops_admin, storage_admin, array_admin) mapped to directory groups with pureds role setattr, API tokens per user, and an audit trail you can list with pureaudit list or send to syslog.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_g: "Directory group"
n_r: "Role"
n_a: "Actions"
n_l: "Audit trail"
n_g -> n_r: "pureds role setattr"
n_r -> n_a
n_a -> n_l
```

- Give people the lowest role that fits their job; keep array_admin for a small group.

## Roles

| Role | Typical use |
|---|---|
| readonly | Monitoring and reporting |
| ops_admin | Day-to-day operations |
| storage_admin | Storage provisioning |
| array_admin | Full array administration |

## Check Access

```bash
pureds list
pureadmin list --api-token
pureaudit list
```

```text title="What to look for"
pureds list shows the directory settings, and pureadmin list --api-token shows which users have tokens
and when they expire. --expose would print the token itself, so don't use it in shared sessions.
pureaudit list shows who ran which command.
```

## Verify

- Each group maps to the intended role, and old tokens are removed

---

## See also

- [FlashArray — Authentication](../authentication/)
- [FlashArray — Hardening](../hardening/)
- [FlashArray — Encryption](../encryption/)
