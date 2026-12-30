---
tags:
  - dell
  - operations
description: "Daily and pre-change health checks for Dell PowerProtect Data Domain."
---
# Data Domain — Health Checks

<div class="kb-summary">
What to check every day and before a change. The limits are our own starting points, not Dell limits.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

!!! warning "These commands haven't been checked against Dell's guide"
    We don't have Dell's *DD OS Command Reference Guide* yet. The commands here are meant to only show information. Check each one in the guide for your exact DD OS version first. If it isn't in the guide, don't run it.

## Daily checks

```d2
direction: down

start: "Check alerts, disks, space,\nreplication and backup connections" {shape: rectangle}
problem: "Are there any errors, or is space low?" {shape: diamond}
record: "Record the results" {shape: rectangle}
keep: "Record the problem\nDon't delete anything, change replication\nor start cleaning" {shape: rectangle}
cause: "Find the cause with the backup team" {shape: rectangle}
safe: "Is it fully understood, with an approved fix?" {shape: diamond}
help: "Contact Dell support\nIf space is low, say it's urgent" {shape: rectangle}
fix: "Follow the approved fix, then check again" {shape: rectangle}

start -> problem
problem -> record: "No"
problem -> keep: "Yes or not sure"
keep -> cause -> safe
safe -> help: "No or not sure"
help -> safe: "Check again with their help"
safe -> fix: "Yes"
fix -> start
```

*This is a general safety rule, not a Dell procedure.*

## Run This Routine

```bash
system show version        # DD OS version
alerts show current        # active alerts
filesys status             # is the file system running?
filesys show space         # space used and free
filesys show compression   # space saved
filesys clean status       # is cleaning running?
disk show state            # disk states
mtree list                 # MTrees and their use
replication status         # replication state
ddboost status             # is DD Boost running?
```

A blank, incomplete or failed result isn't a pass. Find out why.

## What to look for

| Check | Look into it when |
|---|---|
| Alerts | There's any alert you can't explain |
| File system | It isn't running. **Don't turn it on yourself.** Contact Dell support |
| Space used | It's over 80%. Find out what changed with the backup team |
| MTree limit | It's over 85% used |
| Disks | Any disk has failed, is missing or is rebuilding |
| Replication | It's in error, or falling further behind |
| Cleaning | It hasn't finished in over 7 days. Use [the cleaning checks](procedures.md#running-cleaning) |

## Before a change

- [ ] There are no unexplained alerts
- [ ] No disk is failed or rebuilding
- [ ] Replication is up to date
- [ ] No backup, restore or cleaning is running
- [ ] The settings are saved, and you know how to go back

---

## Verify

- Every check gave a clear result
- Problems have an owner and a ticket

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — CLI Reference](../cli-reference/)
- [Data Domain — Common Issues](../../troubleshooting/common-issues/)
