---
tags:
  - dell
  - operations
description: "Plan changes, add storage, clean, and retire storage on Dell PowerProtect Data Domain safely."
---
# Data Domain — Procedures

<div class="kb-summary">
How to plan a change, add or retire storage, and decide whether to start cleaning.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

!!! danger "Setup and change commands removed: don't use saved copies"
    Nobody had checked them against a Dell guide, and our own pages gave different versions of the same command, so some had to be wrong. On a backup system, a wrong command can stop backups, lock data or lose it. Use Dell's guide for your exact DD OS version, or DD System Manager, and make **one approved change at a time**.

## Maintenance Window

```d2
direction: down

plan: "Plan the change with the backup team\nUse an approved change window" {shape: rectangle}
busy: "Are any backups, restores, replication\nor cleaning still running?" {shape: diamond}
wait: "Don't start the change\nWait, or get help from the backup team" {shape: rectangle}
ready: "Are there no unexplained errors, and is the\nconfiguration backed up with a way to go back?" {shape: diamond}
help: "Don't start the change\nContact Dell support" {shape: rectangle}
change: "Make the approved change" {shape: rectangle}
healthy: "Are all the checks healthy,\nand did a test backup and restore work?" {shape: diamond}
stop: "Stop making changes\nContact Dell support" {shape: rectangle}
done: "Record the results and close the window" {shape: rectangle}

plan -> busy
busy -> wait: "Yes or not sure"
wait -> busy: "Check again"
busy -> ready: "No"
ready -> help: "No or not sure"
help -> ready: "Check again with their help"
ready -> change: "Yes"
change -> healthy
healthy -> stop: "No or not sure"
healthy -> done: "Yes"
```

*This is a general safety rule, not a Dell procedure.*

## Add storage for a backup application

1. Agree on the size, how long backups are kept, and who owns them.
2. Pick a name with our [naming rules](../architecture/design-standards.md#names).
3. Create the storage unit and its DD Boost user with DD System Manager or Dell's guide.
4. Set a soft and a hard [space limit](../architecture/design-standards.md#space-limits).
5. Connect the backup software. See [Integrations](../architecture/integrations.md).
6. Run a test backup and a test restore.

## Retire an MTree

!!! danger "Decommissioning steps removed: they could destroy backups for good"
    They deleted the storage and the MTree, then started cleaning straight away. Cleaning reclaims the deleted data's space, so it can make recovery harder or impossible. **Don't delete anything or start cleaning from this page.** Check the exact MTree and storage unit with a second person. Check what uses them, including replication, plus retention and any legal hold. Protect the backups, test a restore, and get approval from the backup and data owners. Then contact Dell support. If something was deleted by mistake, contact Dell support **right away** and ask whether cleaning should be paused. This is a general safety rule, not a vendor procedure.

## How cleaning works

1. The backup software deletes or expires a backup.
2. Data Domain marks data that no other backup uses.
3. Cleaning frees that space. Until it runs, the space still counts as used.

## Running Cleaning

!!! danger "Before you start: cleaning can make recovery impossible"
    Cleaning reclaims space from deleted or expired data. **Don't start it if anything was deleted by mistake, might need to be recovered, is under a legal hold, or you aren't sure.** Contact the backup team and Dell support right away. Check that no backups, restores or replication are running that it could slow down, and get approval. If cleaning is already running, don't stop it just to start again. If it might be reclaiming data you need, contact Dell support **right away** about stopping it. If space is low, get help quickly: waiting can fill the system. **Don't delete backups or shorten how long they're kept just to free space.** This is a general safety rule, not a Dell procedure.

Check whether cleaning is already running. We haven't checked this command against Dell's guide:

```bash
filesys clean status
```

If every check above is done and approved, start cleaning with DD System Manager or Dell's guide.

!!! danger "Schedule change commands removed"
    They were in one block that ended by turning automatic cleaning **off**, so the system could eventually fill up. If data might need to be recovered, contact Dell support **before the next scheduled run**. Otherwise, agree on any change with the backup team. Record the current schedule first, and use Dell's guide for your version. This is a general safety rule, not a Dell procedure.

## Change replication

**Don't change replication to clear an error.** Read [what to do first](common-issues.md#before-you-change-replication).

## Add a disk shelf

Plan this with Dell. Use the hardware guide for your exact model. The old steps here weren't checked.

---

## Verify

- There are no new alerts
- A test backup and a test restore worked
- The change record is complete

---

## See also

- [Data Domain — Health Checks](../health-checks/)
- [Data Domain — CLI Reference](../cli-reference/)
- [Data Domain — Common Issues](../../troubleshooting/common-issues/)
