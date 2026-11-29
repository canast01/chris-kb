---
tags:
  - architecture
  - dell
description: "Design checklist for APEX storage: deployment type, responsibilities, capacity, support access and recovery."
---
# APEX Storage as a Service — Standards

<div class="kb-summary">
Design checklist for APEX storage: deployment type, responsibilities, capacity, support access and recovery.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Standards](../../../../../assets/storage-dell-apex-storage-as-a-service-architecture-design-s.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

## Upgrade Notes

Don't assume that Dell does every upgrade. Follow [Install & Upgrade](../../operations/install-upgrade/)
to confirm who does each task.

## Design Standards

- **Responsibilities:** list every task, and have your team and Dell agree on who does it
- **Agreement:** record the term, capacity limits, charges, support hours and response times
- **Capacity:** plan for growth, and allow for how long Dell says extra capacity will take
- **Support access:** check with Dell whether you need a backup gateway and which setups
  are supported
- **Host paths:** follow the array's guide, and test losing a path before you go live
- **Recovery:** keep a copy of your data away from the array, and test restoring it
- **Exit plan:** agree on how data will be moved, checked and securely wiped

---

## See also

- [Apex Storage As A Service — How It Works](../how-it-works/)
- [Apex Storage As A Service — Integrations](../integrations/)
