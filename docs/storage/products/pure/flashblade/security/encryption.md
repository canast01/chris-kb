---
description: "FlashBlade encryption: data at rest, certificates and TLS, from Everpure's public documentation."
tags:
  - pure
  - security
---
# FlashBlade — Encryption

<div class="kb-summary">
FlashBlade encrypts data at rest; manage certificates for management and data interfaces with the certificates API and TLS policies, and check Everpure's FlashBlade documentation for key management options in your version.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_d: "Data"
n_f: "Flash"
n_c: "Certificates,\nTLS policies"
n_i: "Interfaces"
n_d -> n_f: "encrypted"
n_c -> n_i
```

- Earlier versions of this page described key-management commands we couldn't find in a public Everpure
  document; they've been removed.

## Facts

| Item | Detail |
|---|---|
| Data at rest | Encrypted; Everpure lists encryption among FlashBlade's security features |
| Certificates | `/certificates`, `/certificates/certificate-signing-requests` |
| TLS | `/network-interfaces/tls-policies` |

Check Everpure's FlashBlade security documentation for FIPS status and key management in your version.

## Verify

- Certificates are valid and from your CA

---

## See also

- [FlashBlade — Hardening](../hardening/)
- [FlashBlade — Authentication](../authentication/)
- [FlashBlade — Access Control](../access-control/)
