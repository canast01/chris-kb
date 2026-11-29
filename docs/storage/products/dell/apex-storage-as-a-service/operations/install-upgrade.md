---
tags:
  - dell
  - operations
description: "How to plan APEX storage upgrades: confirm the deployment type, who does each task and the maintenance window."
---
# APEX Storage as a Service — Install & Upgrade

<div class="kb-summary">
How to plan APEX storage upgrades: confirm the deployment type, who does each task and the maintenance window.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Install & Upgrade](../../../../../assets/storage-dell-apex-storage-as-a-service-operations-install-up.svg)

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

## Plan an upgrade

Dell's responsibility tables have columns for Dell Technologies and the customer. The
copy used for this review lost its column layout, so **this page doesn't say who does
each upgrade task**. The guides include these lines:

| Guide | Wording |
|---|---|
| Customer-managed | "Coordinate and support code upgrades (two nondisruptive code upgrades (NDU) per year)." |
| Customer-managed | "Support code upgrades within an N-1 release at a minimum." |
| Dell-managed | "Coordinate and support software and code upgrades." |
| Dell-managed | "Select the fixed monthly change and maintenance window for system updates." |

1. Find out if your deployment is customer-managed or Dell-managed.
2. Open the matching guide above, and check which column each task is in.
3. Ask Dell to confirm who starts the upgrade, the maintenance window, the supported
   versions and any expected interruption.
4. Check host compatibility and paths, and make sure your backups can be restored.
5. Don't start an upgrade until Dell confirms that it's your task. If it isn't, agree
   on the timing with Dell.
6. After the upgrade, run the [health checks](../health-checks/) and test your applications.

---

## Verify

- Dell or your team confirmed the installed version
- The health check returned 0, using data from after the upgrade
- Every expected host path and application works

---

## See also

- [Apex Storage As A Service — Procedures](../procedures/)
- [Apex Storage As A Service — Health Checks](../health-checks/)
