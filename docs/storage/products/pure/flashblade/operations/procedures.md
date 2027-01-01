---
description: "FlashBlade procedures: data VIPs, file systems and S3 setup, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashBlade — Procedures

<div class="kb-summary">
Common FlashBlade tasks with commands from Everpure's public documents: create a data VIP, create an NFS file system and add NFSv4.1, list file systems and data interfaces; S3 accounts, users and buckets through the REST API.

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
n_v: "Data VIP"
n_f: "File system"
n_p: "Protocols"
n_s: "S3 account,\nuser, bucket"
n_v -> n_f
n_f -> n_p
n_p -> n_s
```

- Earlier versions of this page used a `purefb` CLI that doesn't exist.

## File

```bash
purenetwork vip create --address 10.20.30.41 --servicelist data data-vip2
purefs create projects01 --size 10T --default-exports nfs
purefs add projects01 --protocol nfsv4.1
purefs list
```

```text title="What to look for"
The VIP and file system are listed; clients mount through the data VIP.
```

## S3 (REST)

| Step | Resource |
|---|---|
| Account | `POST /api/2.31/object-store-accounts` |
| User | `POST /api/2.31/object-store-users` |
| Access key | `POST /api/2.31/object-store-access-keys` |
| Bucket | `POST /api/2.31/buckets` |

## Verify

- A client reads and writes through the new export or bucket

---

## See also

- [FlashBlade — Health Checks](../health-checks/)
- [FlashBlade — CLI Reference](../cli-reference/)
- [FlashBlade — Common Issues](../../troubleshooting/common-issues/)
