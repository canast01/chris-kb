---
description: "Aria Operations integrations: adapters, management packs, Aria Operations for Logs, authentication sources, load balancers and the API, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-operations
  - vmware
---
# Aria Operations — Integrations

<div class="kb-summary">
What VMware Aria Operations 8.18 integrates with: adapters and management packs for vCenter and other endpoints, Aria Operations for Logs for log analysis, authentication sources, load balancers, and the REST API.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Integrations

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    O["Aria Operations"] --> V["vCenter adapter"]
    O --> M["Management packs"]
    O --> L["Aria Operations<br/>for Logs"]
    O --> A["Authentication sources"]
    O --> B["Load balancer"]
```

| Integration | Use |
|---|---|
| Adapters and management packs | Collect data from vCenter and other endpoints (**Integrating Data Sources** in the guide) |
| Aria Operations for Logs | Log analysis from inside Aria Operations |
| Authentication sources | Import users and groups (for example from Active Directory) |
| Load balancers | The guide's appendix covers HAProxy, Citrix NetScaler, NSX-V, NSX-T and NSX Advanced Load Balancer |
| REST API | `https://<node>/suite-api`, with token authentication |
| PowerCLI | Windows PowerShell access for administration and scripts |

---

## See also

- [Aria Operations — How It Works](../how-it-works/)
- [Aria Operations — Deploy](../../deploy/)
