---
description: "Aria Operations known limits: remote collectors, content overwritten at upgrade, HA and CA not DR, snapshots and disks, partial restores, from Broadcom's 8.18 documentation."
tags:
  - troubleshooting
  - aria-operations
  - vmware
  - known-issues

---
# Aria Operations — Known Issues

<div class="kb-summary">
Known limits of VMware Aria Operations 8.18 stated in Broadcom's documentation, and where each release's known issues are listed.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. The issues earlier versions of this page listed couldn't be traced to Broadcom's documents and have been
removed.

```mermaid
flowchart LR
    L["Limit"] --> G["8.18 guide"]
    R["Release issues"] --> N["Release notes<br/>8.18.0 to 8.18.8"]
```

| Limit | Details |
|---|---|
| Remote collectors | No new deployments since 8.10; replace with cloud proxies before 8.16 (KB 83059) |
| Upgrades | Overwrite changes to out-of-the-box content |
| HA and continuous availability | Not disaster recovery; Site Recovery Manager is the only supported DR tool |
| Disk growth | Not possible on VMs with snapshots |
| Restores | Restoring part of a cluster isn't supported |
| Quiesced snapshots | Unsupported for backups of a running cluster |

## Release Issues

Each release's known issues are in its release notes in Broadcom's
[8.18 documentation](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf).

---

## See also

- [VMware Aria Operations — Common Issues](../common-issues/)
- [VMware Aria Operations for Logs — Known Issues](../../aria-operations-for-logs/troubleshooting/known-issues.md)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
