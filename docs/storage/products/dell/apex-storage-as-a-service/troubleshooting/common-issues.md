---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Common APEX storage problems and safe first checks for health data, paths, capacity and billing."
---
# APEX Storage as a Service — Common Issues

<div class="kb-summary">
Common APEX storage problems and safe first checks for health data, paths, capacity and billing.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Common Issues](../../../../../assets/storage-dell-apex-storage-as-a-service-troubleshooting-commo.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

| Problem | Check first | What to do |
|---|---|---|
| A system looks offline or out of date | Host access, then the SCG connection | If hosts can still use the storage, look at the support connection. See [Diagnostics](../diagnostics/) |
| SCG can't reach Dell | DNS, the proxy, ports **443 and 8443**, and TLS inspection | Compare them with the [network rules](../../architecture/ports/) |
| The health check returns 3 | The message it shows | Check the system by hand, and don't treat it as healthy |
| A host loses paths | Other hosts, recent changes, cables, zoning and the network | Collect the details before you change anything |
| Usage or charges look wrong | The dates, units and rules in your agreement | Ask Dell how the number was worked out |
| More capacity is needed | Growth, the agreement's limits and the delivery time | Ask Dell early. Don't delete data or snapshots unless the owner agrees |
| Performance is poor | Host paths, recent changes, and the workload | Compare it with your agreement, then contact Dell with the details |

---

## Verify resolution

- Applications work, and every expected host path is working
- Health data is recent, and the health check returns 0

---

## See also

- [Apex Storage As A Service — Diagnostics](../diagnostics/)
- [Apex Storage As A Service — Escalation](../escalation/)
- [Apex Storage As A Service — Health Checks](../../operations/health-checks/)
