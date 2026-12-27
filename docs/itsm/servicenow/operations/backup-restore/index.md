---
tags:
  - servicenow
  - operations
description: "ServiceNow recovery: restore deleted records within seven days, roll back scripts, patches and clones, clone an instance safely and export data as XML."
---
# ServiceNow — Backup & Restore

<div class="kb-summary">
ServiceNow makes the backups. But you can restore deleted records yourself, roll back a script or a clone, and most of this only works for a few days.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

w: "What went wrong?"
d: "Record deleted"
s: "Script did damage"
c: "Clone was a mistake"
u: "Patch or plugin\ncauses problems"
g: "Much data wrong,\nor not sure"
dr: "Delete Recovery,\n7 days"
sr: "Script Execution\nHistory, 7 days"
cr: "Clone rollback,\n7 days"
ur: "Rollback Contexts,\n10 days"
n: "Stop, change nothing,\ncall Now Support"

w -> d -> dr
w -> s -> sr
w -> c -> cr
w -> u -> ur
w -> g -> n
```

## Before you begin

- **Time counts.** Write down when it happened, and start straight away.
- Stop what caused it: the scheduled job, the import, the script.
- **A rollback deletes data too:** also evidence of the cause. Save what you need first, as a screenshot or export.
- Not sure? Then don't try things out on production. Open a case with Now Support.

## How long do I have?

| What | Where | Time |
|---|---|---|
| Deleted record with everything that was deleted along with it | *Rollback & Recovery > Delete Recovery* | 7 days |
| Deleted record in an audited table | *System Definition > Deleted Records* | Longer, but without everything deleted along with it |
| Background script | *Rollback & Recovery > Script Execution History* | 7 days, only if **Record for Rollback** was selected |
| Patch, plugin | *Rollback & Recovery > Rollback Contexts* | 10 days by default |
| Clone | *Clone Admin Console > Clone Home* | 7 days, only the latest. For sharded instances 2 days |

Delete Recovery works with MySQL and MariaDB. On your own servers with Oracle there's only rollback, and with SQL Server neither.

## Restore a deleted record

Role: `admin`.

1. *Rollback & Recovery > Delete Recovery*
2. Open the entry. **Check what it contains:** other records may belong to it.
3. *Related Links > Rollback...*
4. Type `yes`, and confirm.
5. Read the summary, open the record, and check its connections, such as tasks and attachments.

If it isn't listed there: *System Definition > Deleted Records*. There, **Undelete Record** brings back only this one record. It's inserted again, so **business rules can run** and, for example, send emails or change other records. If both choices are offered, **Undelete With Related** is more complete.

## A script has changed or deleted too much

1. *Rollback & Recovery > Script Execution History*
2. Open the run, and check time and user.
3. Roll back. Records that someone has changed since then aren't touched. Look at these by hand.

For next time: before running a script, select **Record for Rollback**, and count first how many records it will change.

## Clone an instance

A clone copies production to a test instance. **Everything on the target is overwritten.**

!!! danger "Look at the target twice"
    Source is production, target is test. The other way round, you lose production data.

### Before

- [ ] Everyone who works on the target knows about it
- [ ] Update sets on the target are completed and **exported**. Otherwise the work is gone
- [ ] *Preserve Data* contains what must stay on the target: addresses of test systems, sign-in, own system properties
- [ ] *Exclude Tables* contains what doesn't belong there, such as large attachments or personal data
- [ ] If you exclude or preserve users, do it with **all** the related tables. Otherwise nobody may be able to sign in. The list is in the guidelines below
- [ ] A cleanup script switches off emails and connections to production systems on the target

### Start

1. On the source: *Clone Admin Console > Request Clone*. Role: `clone_admin`.
2. Select target, profile and time. Two clones to the same target must be at least 5 days apart.
3. By default, the latest daily backup is used. It can be up to 36 hours old. If you need newer data, choose **On-demand backup**.
4. Check everything, then submit.

### Afterward, before others use it

- [ ] The name of the instance and the color of the header show that it's **test**
- [ ] **Outgoing email is off**, or goes to a test mailbox
- [ ] REST and SOAP addresses, OAuth, single sign-on and LDAP point to test systems. No production passwords
- [ ] MID Servers are *Up*. The clone copies users, but not the MID Server table, so passwords often no longer match
- [ ] Scheduled jobs: none that write to production. In the *Scheduled Jobs Dashboard*, look at *Stuck Jobs*
- [ ] Real personal data is protected as on production, or anonymized

### Roll back a clone

*Clone Admin Console > Clone Home >* tile of the clone *> Rollback*. Work done on the target since the clone is lost.

## Export records as XML

Good for a few records, for example before a delicate change.

1. Filter the list, right-click a column heading > *Export > XML*.
2. To import: in any list, right-click a column heading > *Import XML*.

Watch out:

- **Business rules don't run** when importing, and nothing is checked.
- Records with the same `sys_id` are the same record. An old file can overwrite newer data.
- Images aren't included.
- Connected records in other tables aren't exported with it.

This isn't a replacement for a backup.

## When only a full restore helps

You can't do that yourself. Open a case with Now Support with the highest priority that fits, and **call**. Have ready:

- Instance, and exact time of the event in UTC
- What's wrong, and which tables are affected
- What was stopped, and what has been changed since
- Who on your side decides that newer data may be lost

Ask **now**, not in an emergency: how long backups are kept, how a restore works and how long it takes. It's in your contract, and this page can't tell you.

## Practice it

Twice a year on a test instance: delete a test record with tasks and an attachment, restore it, write down the time.

## Sources

- [Roll back and delete recovery](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/rollback-delete-recovery.html)
- [Delete Recovery](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/delete-recovery.html)
- [Deleted Records](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/t_RestoreADeletedRecordAndRef.html)
- [Exploring Instance Clone](https://www.servicenow.com/docs/r/platform-administration/exploring-instance-clone.html)
- [Request a clone](https://www.servicenow.com/docs/r/platform-administration/t_StartAClone.html)
- [Guidelines for excluding tables](https://www.servicenow.com/docs/r/platform-administration/clone-exclusions-guidelines.html)
- [Roll back a clone](https://www.servicenow.com/docs/r/platform-administration/roll-back-a-cac-clone.html)
- [XML export and import](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/c_ExportAndImportXMLFiles.html)

## See also

- [ServiceNow — Install & Upgrade](../install-upgrade/index.md)
- [ServiceNow — Health Checks](../health-checks/index.md)
