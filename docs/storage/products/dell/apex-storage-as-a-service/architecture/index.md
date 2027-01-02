---
tags:
  - architecture
  - dell
description: "How APEX storage fits together: deployment types, shared responsibilities, support connections and design."
---
# APEX Storage as a Service — Architecture

<div class="kb-summary">
How APEX storage fits together: deployment types, shared responsibilities, support connections and design.

*Applies to: APEX Storage-as-a-Service*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Dell AIOps, the support gateway and your own tools.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Responsibilities, capacity, support access and recovery.</span></a>
</div>

## In one picture

```d2
direction: down

apps: "Your applications" {shape: rectangle}
array: "Storage system" {shape: rectangle}
scg: "Support gateway" {shape: rectangle}
dell: "Dell support" {shape: rectangle}

apps -> array: "Read and write data"
array -> scg: "Support data (if used)"
scg -> dell: "Ports 443 and 8443"
```


## Deployment types

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

The storage platform depends on your agreement. Use that platform's section for setup,
security and troubleshooting.
