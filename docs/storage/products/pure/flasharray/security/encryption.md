---
description: "FlashArray encryption: AES-256 at rest, FIPS 140-2 and 140-3 validation, and KMIP key management, from Everpure's public documentation."
tags:
  - pure
  - security
---
# FlashArray — Encryption

<div class="kb-summary">
FlashArray encrypts all data at rest with AES-256. The cryptographic module holds FIPS 140-2 (certificate 4109) and FIPS 140-3 (certificate 4937) validation. External key management uses KMIP, which also enables rapid data locking.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    D["Data"] -->|"AES-256"| F["Flash"]
    K["KMIP server"] -.->|"rapid data locking"| A["Array keys"]
```

- Encryption at rest is always on; there is nothing to enable.
- Earlier versions of this page used a key-management command that isn't in any public Everpure document;
  it's been removed. KMIP is managed in the GUI or REST API (`/api/2.59/kmip`, `/kmip/test`).

## Facts

| Item | Detail |
|---|---|
| Algorithm | AES-256 for data at rest |
| FIPS 140-2 | NIST CMVP certificate 4109 |
| FIPS 140-3 | NIST CMVP certificate 4937 |
| External keys | KMIP, including rapid data locking |
| In flight | Host iSCSI traffic is clear text unless you use CHAP or a closed network (Everpure SAN guidance) |

Check the certificates on [NIST's CMVP site](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/4937).

## Verify

- The KMIP test passes, if you use KMIP

---

## See also

- [FlashArray — Hardening](../hardening/)
- [FlashArray — Authentication](../authentication/)
- [FlashArray — Access Control](../access-control/)
