---
description: "FlashBlade hardening checklist from Everpure's public documentation and REST specification."
tags:
  - pure
  - security

---
# FlashBlade — Hardening

<div class="kb-summary">
Hardening FlashBlade: directory login with roles, short-lived API tokens, management access and SSH certificate policies, remote logging, NTP, SafeMode and WORM for protection, and supported Purity//FB versions.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    I["Identity"] --> A["Access policies"] --> L["Logging, NTP"] --> S["SafeMode, WORM"]
```

- Earlier versions of this page used a `purefb` CLI that doesn't exist.

## Checklist

| Area | Action |
|---|---|
| Identity | Directory services over LDAPS, roles per group ([Authentication](authentication.md)) |
| Tokens | Expire and remove unused API tokens (`/admins/api-tokens`) |
| Access | Management access and SSH certificate authority policies |
| Logging | Remote log targets and audit (`/audits`) |
| Time | NTP configured |
| Ransomware | SafeMode and WORM data policies (`/file-systems/worm-data-policies`) |
| Software | A supported Purity//FB release ([Release Notes](../release-notes.md)) |

## Verify

- Each item is checked and recorded

---

## See also

- [FlashBlade — Authentication](../authentication/)
- [FlashBlade — Access Control](../access-control/)
- [FlashBlade — Encryption](../encryption/)
