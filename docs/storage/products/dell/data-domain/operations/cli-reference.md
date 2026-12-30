---
tags:
  - dell
  - operations
description: "View-only commands for Dell PowerProtect Data Domain, and what was removed from this page."
---
# Dell Data Domain CLI Reference

<div class="kb-summary">
A short list of commands that show the state of the system. Everything that changed settings has been removed.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Dell Data Domain CLI Reference](../../../../../assets/storage-dell-data-domain-operations-cli-reference.svg)

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

!!! warning "These commands haven't been checked against Dell's guide"
    We don't have Dell's *DD OS Command Reference Guide* yet. The commands here are meant to only show information. Check each one in the guide for your exact DD OS version first. If it isn't in the guide, don't run it.

## Show the state of the system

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

## Why the other commands are gone

!!! danger "Setup and change commands removed: don't use saved copies"
    Nobody had checked them against a Dell guide, and our own pages gave different versions of the same command, so some had to be wrong. On a backup system, a wrong command can stop backups, lock data or lose it. Use Dell's guide for your exact DD OS version, or DD System Manager, and make **one approved change at a time**.

The old page gave different forms of the same command for alerts, NFS, SMB, users, support bundles, limits and time settings. It also showed **a password inside a support bundle command**. If you used that command, change the password.

## Port commands

Veeam's documentation names two commands that change NFS ports: `nfs set server-port` and `nfs set mountd-port`. Both need Dell's restricted SE mode, so **only use them with Dell support**. Source: [Veeam: ports](https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html).

---

## Verify

- The command is in Dell's guide for your version
- The result is complete and has no errors

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — Scripts](../scripts/)
- [Data Domain — Health Checks](../health-checks/)
