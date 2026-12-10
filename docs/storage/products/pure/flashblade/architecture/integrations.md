---
description: "FlashBlade integrations: VMware NFS, backup, S3 applications, analytics, AI and automation, from Everpure's public documentation."
tags:
  - architecture
  - pure
---
# FlashBlade — Integrations

<div class="kb-summary">
FlashBlade integrations from Everpure's public documents: NFS datastores for VMware, backup targets, S3 applications (including AWS CLI and s5cmd), analytics platforms such as Splunk and Elastic, AI pipelines, Pure1 and the REST API.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Overview

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    FB["FlashBlade"] --> V["VMware NFS"]
    FB --> B["Backup targets"]
    FB --> S["S3 apps,<br/>Splunk, AI"]
```

- Earlier versions of this page filtered alerts on an alert state that doesn't exist; alert states
  are open, closing, closed and waiting to downgrade (`flagged` is a separate true/false field).

## Integrations

| Area | Notes |
|---|---|
| VMware | NFS datastores; Everpure's [User Guides for VMware Solutions](https://support.everpuredata.com/r/user-guides-for-vmware-solutions/user-guides-for-vmware-solutions) |
| S3 applications | AWS S3-compatible API; Everpure lists AWS CLI s3 and s3api, and s5cmd |
| Analytics | Everpure publishes Splunk and Elastic guides for FlashBlade object storage |
| Backup | NFS, SMB or S3 backup repositories |
| Automation | [REST API 2.x](https://github.com/PureStorage-OpenConnect/swagger), `py-pure-client`, Ansible collection `purestorage.flashblade` |

```bash
read -rs PURE_API_TOKEN
curl -s -D - -o /dev/null --cacert fb-ca.pem -X POST -H "api-token: $PURE_API_TOKEN" https://fb01.example.local/api/login | grep -i x-auth-token
```

```text title="What to look for"
The x-auth-token header is the session token for later calls, for example
GET /api/2.31/alerts?filter=state='open'.
```

## Verify

- Each integration is listed in Everpure's documentation for your Purity//FB version

---

## See also

- [FlashBlade — How It Works](../how-it-works/)
- [FlashBlade — Design Standards](../design-standards/)
