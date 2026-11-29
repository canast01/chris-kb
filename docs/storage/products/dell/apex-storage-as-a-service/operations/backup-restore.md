---
tags:
  - dell
  - operations
description: "Plan APEX storage backups: confirm who does each task, protect the keys and test a restore."
---
# APEX Storage as a Service — Backup & Restore

<div class="kb-summary">
Plan APEX storage backups: confirm who does each task, protect the keys and test a restore.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Backup & Restore](../../../../../assets/storage-dell-apex-storage-as-a-service-operations-backup-res.svg)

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

## Plan your backups

Array snapshots aren't a full backup if they're stored on the same system. Keep another
copy that a fault, mistake or attack on that array can't reach.

1. Agree on who backs up and restores each workload, and write it down.
2. Use a backup product that supports your array and applications.
3. Set how much data you can afford to lose, and how quickly you need it back.
4. If you manage encryption keys, back them up separately using the array's guide.
   Dell's customer-managed guide lists "Manage D@RE encryption key backups", so check
   which column that task is in.
5. Keep API keys in a password vault, and a copy of your agreement somewhere safe.

## Test a restore

1. Restore to a **new** location, not over live data.
2. Ask the application owner to check the restored data.
3. Record how long it took and how old the data was, and compare both with your targets.
4. Delete the test copy only after the owner agrees, and check its name first.

Before any real restore, confirm the steps in the array's guide and stop anything that
writes to the target. A restore can overwrite newer data.

---

## Verify

- The latest backup finished, and its contents were checked
- A recent test restore worked and met your targets

---

## See also

- [Apex Storage As A Service — Procedures](../procedures/)
- [Apex Storage As A Service — Health Checks](../health-checks/)
- [Apex Storage As A Service — Common Issues](../../troubleshooting/common-issues/)
