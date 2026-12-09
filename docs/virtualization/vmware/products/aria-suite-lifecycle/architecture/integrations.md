---
description: "Aria Suite Lifecycle integrations: vCenter, Aria products, VMware Identity Manager, NSX load balancers, cloud services and source control, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-lcm
  - vmware

---
# Aria Suite Lifecycle — Integrations

<div class="kb-summary">
What VMware Aria Suite Lifecycle 8.18 connects to: vCenter data centers for deployments, the Aria products it manages, VMware Identity Manager, NSX load balancers, VMware cloud services for updates and Marketplace, and source control for content.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Integrations

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    L["Aria Suite Lifecycle"] --> V["vCenter data centers"]
    L --> I["VMware Identity Manager"]
    L --> N["NSX load balancer"]
    L --> C["VMware cloud services"]
    L --> G["Source control (GitLab)"]
```

| Integration | Use |
|---|---|
| vCenter | Data centers where products are deployed (**Add and manage data center associations**) |
| VMware Identity Manager | Sign-in and tenants for the Aria products |
| NSX load balancer | Load balancing for clustered products |
| VMware cloud services | Online upgrades, patches, compatibility data and Marketplace, over outbound 443 |
| Source control | Content pipelines with GitLab, for Content Management |
| SMTP | Email notifications |

---

## See also

- [Aria Suite Lifecycle — How It Works](../how-it-works/)
- [Aria Suite Lifecycle — Deploy](../../deploy/)
