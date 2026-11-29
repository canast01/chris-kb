---
tags:
  - architecture
  - dell
description: "How APEX storage connects to Dell AIOps, the support gateway, the arrays and your own tools."
---
# APEX Storage as a Service — Integrations

<div class="kb-summary">
How APEX storage connects to Dell AIOps, the support gateway, the arrays and your own tools.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Integrations](../../../../../assets/storage-dell-apex-storage-as-a-service-architecture-integrat.svg)

| Connection | What to know |
|---|---|
| Dell AIOps (formerly CloudIQ) | Shows system health, and has a [REST API](../../operations/cli-reference/) |
| Secure Connect Gateway (SCG) | Connects supported products to Dell for alerts, remote support and inventory. See [Network Requirements](../ports/) |
| APEX Console | Check your agreement for which tasks and reports it includes |
| Storage arrays | Use each array's own guide for host and management settings |
| Your own tools | Use documented APIs only. The AIOps guide used here doesn't cover APEX billing or subscriptions |

## Notes on APEX Management Boundaries

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

Agree on who does each of these tasks **before** you go live: volumes and host access,
zoning, upgrades, snapshots, backups, key backups, user access, monitoring, capacity,
hardware repairs and secure removal.

---

## See also

- [Apex Storage As A Service — How It Works](../how-it-works/)
- [Apex Storage As A Service — Design Standards](../design-standards/)
