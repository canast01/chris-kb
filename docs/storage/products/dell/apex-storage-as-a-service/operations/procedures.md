---
tags:
  - dell
  - operations
description: "Safe steps for APEX incidents, maintenance, capacity requests, data protection and migrations."
---
# APEX Storage as a Service — Procedures

<div class="kb-summary">
Safe steps for APEX incidents, maintenance, capacity requests, data protection and migrations.

*Applies to: APEX Storage-as-a-Service*
</div>

> Part of the [APEX Storage as a Service](../index.md) reference.

---

```d2
direction: right

check: "Check hosts and health" {shape: rectangle}
owner: "Confirm who does the task" {shape: rectangle}
act: "Make the agreed change" {shape: rectangle}
verify: "Test the result" {shape: rectangle}

check -> owner
owner -> act
act -> verify
```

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

## Incident Triage

1. Check whether applications and hosts can still use the storage.
2. Run the [health check](../health-checks/). Treat exit code 3 as UNKNOWN.
3. Review recent changes and planned maintenance.
4. Collect the host details on the [Escalation](../../troubleshooting/escalation/) page **before** you change anything.
5. Contact Dell using the support method and severity levels in your agreement.

## Maintenance Window

1. Confirm the time, the owner, the expected interruption and the rollback plan with Dell.
2. Tell the application owners, and avoid other changes at the same time.
3. Check host paths, health and backups before you start.
4. Afterwards, check host paths and applications, and run the health check with new data.
5. If something isn't right, stop and contact Dell.

## Request Capacity Expansion

1. Check current use, expected growth and the limits in your agreement.
2. Ask Dell about the cost, delivery time, work involved and any interruption.
3. Get approval, then send the request the way your agreement says.
4. Afterwards, check the capacity on the array and in the report named in your agreement.

## Configure Data Protection Policy

1. Agree on what to protect, how often and how long to keep copies.
2. Confirm who sets it up and which product manages it, then follow that product's guide.
3. Check that old copies aren't removed until a newer copy has been checked.
4. Test a restore to a new location. See [Backup & Restore](../backup-restore/).

## Review Service Levels

1. Use the service levels and reports in your agreement.
2. Check the dates, units and how each number is measured.
3. Send any differences to Dell, and keep copies of the evidence.

## Plan a Migration

1. Agree on the method, owners, timing, downtime and rollback plan with Dell.
2. Make a separate backup and test restoring it.
3. Test the migration with a small workload first.
4. Before the final switch, stop changes to the source and copy any remaining changes, as your migration plan says.
5. Ask application owners to check the new copy.
6. Keep the old copy until the owners approve its removal. Don't wipe anything because a set number of days has passed.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Apex Storage As A Service — Health Checks](../health-checks/)
- [Apex Storage As A Service — CLI Reference](../cli-reference/)
- [Apex Storage As A Service — Common Issues](../../troubleshooting/common-issues/)
