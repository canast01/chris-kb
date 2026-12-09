---
description: "How Aria Suite Lifecycle works: My Services, Lifecycle Operations, Locker, Identity and Tenant Management, Content Management and requests, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-lcm
  - vmware

---
# Aria Suite Lifecycle — How It Works

<div class="kb-summary">
How VMware Aria Suite Lifecycle works: from the My Services dashboard it offers Lifecycle Operations (environments, installs, upgrades, day-2 actions), the Locker (certificates, licenses, passwords), Identity and Tenant Management, Content Management and Marketplace. Each action runs as a request you can track.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Services

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    M["My Services"] --> LO["Lifecycle Operations<br/>(environments, upgrades)"]
    M --> LK["Locker<br/>(certs, licenses, passwords)"]
    M --> ID["Identity and Tenant<br/>Management"]
    M --> CM["Content Management"]
    M --> MP["Marketplace"]
```

| Service | What it does |
|---|---|
| Lifecycle Operations | Creates environments (new installs or imports), adds and scales products, upgrades and patches them, and runs day-2 actions |
| Locker | Stores certificates, licenses and passwords used by products |
| Identity and Tenant Management | VMware Identity Manager (Workspace ONE Access) and tenants |
| Content Management | Captures and releases content (for example Aria Automation templates) between endpoints, with source control |
| Marketplace | Content packs and plug-ins |

## Environments and Requests

An **environment** groups products deployed to a data center (a vCenter). The **global environment** holds VMware
Identity Manager. Each install, upgrade or day-2 action is a **request** you can follow in the Requests page.

---

## See also

- [Aria Suite Lifecycle — Standards](../design-standards/)
- [Aria Suite Lifecycle — Deploy](../../deploy/)
- [Aria Suite Lifecycle — Integrations](../integrations/)
