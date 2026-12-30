---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Collect facts about a Dell PowerProtect Data Domain problem without changing anything."
---
# Data Domain — Diagnostics

<div class="kb-summary">
How to collect the facts about a problem without changing anything.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Diagnostics](../../../../../assets/storage-dell-data-domain-troubleshooting-diagnostics.svg)

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

!!! warning "These commands haven't been checked against Dell's guide"
    We don't have Dell's *DD OS Command Reference Guide* yet. The commands here are meant to only show information. Check each one in the guide for your exact DD OS version first. If it isn't in the guide, don't run it.

## Collect the facts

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

Save the full results with the time. Then answer these questions:

- When did it start, and what changed just before?
- Is it one backup job, one server or everything?
- Is any data at risk?

## Test the network

Run these from the backup server. They only test whether the port answers.

```bash
nc -zv <data-domain-address> 111
nc -zv <data-domain-address> 2049
nc -zv <data-domain-address> 2052
```

## Removed from this page

The log message names, disk state meanings, diagnostic shell and support bundle commands had no source. Dell support will tell you what to collect. See [Escalation](escalation.md).

---

## Verify resolution

- The problem is gone and there are no new alerts
- A test backup and a test restore worked

---

## See also

- [Data Domain — Common Issues](../common-issues/)
- [Data Domain — Escalation](../escalation/)
- [Data Domain — Health Checks](../../operations/health-checks/)
