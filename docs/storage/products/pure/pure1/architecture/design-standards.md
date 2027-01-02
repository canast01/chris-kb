---
tags:
  - architecture
  - pure
description: "Set up Pure1 for a team: phone home on every array, roles, tags, alerts to a team mailbox, and one API application per tool."
---
# Pure1 — Design Standards

<div class="kb-summary">
How to set up Pure1 for a team.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
t: "1. Phone home\non every array"
i: "2. Roles"
g: "3. Tags"
n: "4. Alerts to\nthe team"
k: "5. API: one\nkey per tool"
t -> i -> g -> n -> k
```
## Standards

| What | Do this |
|---|---|
| **Phone home** | On for **every** array. Without it, Pure1 shows old data or nothing |
| **Access** | A role for each person, with only the rights that they need. Check it every quarter |
| **Tags** | Owner, site and environment for each array |
| **Alerts** | To a team mailbox, not to one person |
| **API** | One registered application with its own key pair for each tool. Encrypt the private key: `openssl genrsa -aes256` |
| **VMware** | The VM Analytics collector, if you want to see VMs too |

## Verify

- Each array shows new data and has tags
- Each API key has an owner

Sources: [Everpure documentation](https://support.everpuredata.com), [Pure1 REST API 1.7](https://github.com/PureStorage-OpenConnect/swagger), [Python client](https://github.com/PureStorage-OpenConnect/py-pure-client).

## See also

- [How It Works](how-it-works.md)
- [Integrations](integrations.md)
- [Deploy](../deploy/index.md)
