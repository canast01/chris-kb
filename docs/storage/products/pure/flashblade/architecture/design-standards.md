---
description: "FlashBlade design standards: networking, protocols, identity and protection, from Everpure's public documentation."
tags:
  - architecture
  - pure

---
# FlashBlade — Design Standards

<div class="kb-summary">
FlashBlade design points from Everpure's public documentation: separate data VIPs per service on planned subnets, NFS or SMB plus S3 on one platform, identity through Active Directory or LDAP, snapshots and SafeMode for protection, and replication to a second array.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Overview

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    N["Subnets,<br/>data VIPs"] --> P["Protocols:<br/>NFS, SMB, S3"] --> I["Identity"] --> R["Snapshots,<br/>replication"]
```

## Design Points

| Area | Guidance |
|---|---|
| Networking | Plan subnets and data VIPs per service; use link aggregation on the uplinks |
| Protocols | NFS and SMB file systems, S3 buckets; multi-protocol access with a chosen access-control style |
| Identity | Active Directory or LDAP for file users; object store accounts and users for S3 |
| Protection | Snapshot policies, SafeMode, file system and bucket replication |
| Capacity | Watch array space and data reduction; expand blades or chassis as Everpure plans |

Everpure's FlashBlade//S site planning guide covers power, rack and cabling.

## Verify

- The design lists subnets, VIPs, protocols, identity and protection

---

## See also

- [FlashBlade — How It Works](../how-it-works/)
- [FlashBlade — Integrations](../integrations/)
- [FlashBlade — Deploy](../../deploy/)
