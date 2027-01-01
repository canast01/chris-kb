---
description: "ObjectScale (formerly ECS) platform hardening and compliance."
tags:
  - dell
  - security

---
# ObjectScale (formerly ECS) — Hardening

<div class="kb-summary">
Security controls built into ObjectScale (formerly ECS) nodes, from the Data Access Guide: no root logins, sudo with full audit logs, node locking by the Lock Administrator, remote access policy, and compliance namespaces for records retention.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

## Before you begin

<!-- b1-ecs -->
Facts come from Dell's *ECS 3.8.x Data Access Guide* (Rev 1.3, June 2025) and Dell KB 000296965 (ECS rebranding to ObjectScale). Dell's ECS Administration Guide and the ObjectScale 4.x guides were not available for this rewrite, so administration steps that only those guides cover are left out; use Dell's documentation for them. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "admin user"
n_n: "Node"
n_l: "emcsecurity\nLock Administrator"
n_a -> n_n: "sudo (audited)"
n_l -> n_n: "lock / unlock SSH"
```

- Earlier versions of this page used an `ecscli` tool and settings the guide doesn't document.

## Built-in Controls

- Root can't log in to nodes. Administrators use the `admin` user created at installation, with `sudo`,
  and every `sudo` command is logged.
- The guide lists unnecessary ports, naming `ftpd` and `sshd`, as closed.
- The `emcsecurity` user (Lock Administrator role) can lock nodes, which turns off SSH. Unlock them only for
  maintenance. Locking doesn't affect portal or Management REST API users.
- To block Dell remote terminal access, set **Start Remote Terminal** to **Never Allow** in the ESRS Policy Manager.

## Compliance Namespaces

| Rule | Effect |
|---|---|
| Set at namespace creation only | Can't be added later or turned off |
| Every bucket needs retention greater than zero | CAS buckets may use zero if **Enforce Retention Information in Object** is on |
| A bucket with data can't be deleted | Whatever its retention |
| **Infinite** retention | Objects can never be permanently deleted |

## Checklist

- Use HTTPS ports only and certificates your clients trust.
- Keep nodes locked except during maintenance.
- Give each application its own user, and rotate secret keys.

## Verify

- Nodes are locked outside maintenance windows
- Clients use HTTPS ports

---

## See also

- [Ecs — Authentication](../authentication/)
- [Ecs — Access Control](../access-control/)
- [Ecs — Encryption](../encryption/)
