---
tags:
  - architecture
  - dell
description: "An introduction to APEX storage: deployment types, shared responsibilities, health data and planning."
---
# APEX Storage as a Service — How It Works

<div class="kb-summary">
An introduction to APEX storage: deployment types, shared responsibilities, health data and planning.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — How It Works](../../../../../assets/storage-dell-apex-storage-as-a-service-architecture-how-it-w.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

```d2
direction: right

apps: "Your applications" {shape: rectangle}
array: "Storage system" {shape: rectangle}
scg: "Support gateway" {shape: rectangle}
dell: "Dell support" {shape: rectangle}

apps -> array: "Read and write data"
array -> scg: "Support data (if used)"
scg -> dell: "Ports 443 and 8443"
```

The support gateway doesn't carry your applications' data. Some setups may connect to
Dell in another way.

## Overview

Dell's guides describe **customer-managed** and **Dell-managed** deployments. Each guide
splits tasks between Dell, the service provider, and the customer. The customer-managed
guide covers block storage, file storage and backup targets.

Your agreement sets the hardware, capacity, charges, service levels and term. Product
and service names have changed over time, so use the names in your agreement.

## Health data

Dell AIOps (formerly CloudIQ) can show system health. It can be missing or out of date,
so check when each system last reported. An old "Good" result says nothing about today.

## Best Practices

| Recommendation | Detail |
|---|---|
| Agree on every task | Include upgrades, backups, key backups, user access and secure removal |
| Watch capacity | Use the limits and reports in your agreement |
| Check health and contact times | Treat missing or old data as UNKNOWN |
| Keep a separate backup | Test restoring it regularly |
| Keep support details handy | Include agreement details, serial numbers and contacts |

---

## See also

- [Apex Storage As A Service — Design Standards](../design-standards/)
- [Apex Storage As A Service — Integrations](../integrations/)
