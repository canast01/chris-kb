---
description: "FlashArray integrations: VMware, Microsoft, Linux, backup, Pure1 and automation, from Everpure's public documentation."
tags:
  - architecture
  - pure

---
# FlashArray — Integrations

<div class="kb-summary">
FlashArray integrations documented publicly by Everpure: VMware (vSphere plug-in, vVols, VCF, vMSC with ActiveCluster, SRM), Microsoft (Hyper-V, Azure Local, SQL Server), Linux host best practices, backup products, Pure1 and the REST API and SDKs.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Overview

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    FA["FlashArray"] --> VM["VMware"]
    FA --> MS["Microsoft"]
    FA --> AU["REST, Python,<br/>PowerShell, Ansible"]
```

## Integrations

| Area | Public Everpure guide |
|---|---|
| VMware | [User Guides for VMware Solutions](https://support.everpuredata.com/r/user-guides-for-vmware-solutions/user-guides-for-vmware-solutions): vVols, VCF principal storage, vMSC with ActiveCluster, SRM |
| Microsoft | [Microsoft Platform Guide](https://support.everpuredata.com/r/microsoft-platform-guide/microsoft-platform-guide): Hyper-V, Azure Local, failover clusters, SQL Server, the PowerShell SDK |
| Linux | RHEL iSCSI and NVMe-TCP best practices and troubleshooting articles |
| Databases | ActiveCluster guides for SQL Server, Oracle and SAP HANA |
| Automation | [REST API 2.x](https://github.com/PureStorage-OpenConnect/swagger), the Python client (`py-pure-client`), PowerShell SDK 2, Ansible collection `purestorage.flasharray` |
| Monitoring | Pure1 (telemetry, analytics, upgrades) |

Check each guide's version notes; many steps differ by Purity//FA release.

## Verify

- Each integration you use is listed in its Everpure guide for your Purity version

---

## See also

- [FlashArray — How It Works](../how-it-works/)
- [FlashArray — Design Standards](../design-standards/)
