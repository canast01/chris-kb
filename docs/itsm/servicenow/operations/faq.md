---
tags:
  - servicenow
  - faq
  - operations
description: "ServiceNow FAQ: version, deleted records, backups, upgrades, assignment, CI classes, slow pages and the API."
---
# ServiceNow — Frequently Asked Questions

<div class="kb-summary">
Short answers, with a link to the details.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

q: "Question"
u: "How do I use it?"
a: "Role, menu or\nsetting is missing"
s: "Instance is down,\nor a full restore"
p: "Procedures"
i: "Your ServiceNow\nadministrator"
n: "Now Support"

q -> u -> p
q -> a -> i
q -> s -> n
```

## General

### Which version is running?

Type `stats.do` in the navigator. The page shows the build of the instance. Only administrators, or people from permitted addresses, should be able to see it.

### Why can't I see a menu that's described here?

Usually a role is missing, or the application isn't installed. Ask the administrator, and don't ask for the `admin` role just to see a menu.

## Data

### Can I restore one deleted record?

Yes. *Rollback & Recovery > Delete Recovery* works for **seven days** after the deletion, on MySQL and MariaDB. After that, *System Definition > Deleted Records* may still help if the table is audited. Steps: [Backup & Restore](backup-restore/index.md#restore-a-deleted-record).

### Does ServiceNow make backups?

Yes, daily. Clones use the latest one. You can't open these backups yourself. How long they are kept and what a restore involves is in your contract, or ask Now Support.

### Is a clone a backup?

No. It's overwritten by the next clone, and it leaves out some tables, such as audit and log data by default.

## Configuration

### Why is my incident not assigned to anyone?

Look at the assignment rules, and whether one fits the category or CI. If none fits, the field stays empty. A daily list of tickets without a group catches these.

### How do I add a new CI class?

First look for an existing class that fits. If there really is none, extend the closest one, never start from nothing. Try it with Discovery on a test instance. See [CMDB](../asset-inventory/cmdb/index.md).

## Operation

### Who starts an upgrade?

You schedule it in Now Support, ServiceNow carries it out. Try it first on a copy of production. See [Install & Upgrade](install-upgrade/index.md).

### Can I undo an upgrade?

You can roll back a **patch within the same release**, for 10 days. You can't go back to the previous release that way. See [Going back](install-upgrade/index.md#going-back).

### Everything is slow. Where do I start?

Is it one person, one page or everybody? Then follow [Diagnostics](../troubleshooting/diagnostics/index.md).

### My API query returns too many records. Why?

Probably a field name is wrong. By default, ServiceNow **ignores the invalid part** and returns the rest. See [CLI Reference](cli-reference/index.md#traps).

## Sources

- [Roll back and delete recovery](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/rollback-delete-recovery.html)
- [Exploring Instance Clone](https://www.servicenow.com/docs/r/platform-administration/exploring-instance-clone.html)
- [Table API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_TableAPI.html)

## See also

- [ServiceNow — Operations](index.md)
- [ServiceNow — Troubleshooting](../troubleshooting/index.md)
