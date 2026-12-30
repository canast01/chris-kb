---
tags:
  - dell
  - operations
description: "What to check first when Dell PowerProtect Data Domain backups, replication or disks have a problem."
---
# Data Domain — Common Issues (Operations)

<div class="kb-summary">
What to check first for common problems, and what not to do.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Common Issues (Operations)](../../../../../assets/storage-dell-data-domain-operations-common-issues.svg)

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

!!! warning "These commands haven't been checked against Dell's guide"
    We don't have Dell's *DD OS Command Reference Guide* yet. The commands here are meant to only show information. Check each one in the guide for your exact DD OS version first. If it isn't in the guide, don't run it.

## Before You Change Replication

!!! danger "Don't resync, break or recreate replication to clear an error"
    The destination may hold backups that exist nowhere else, and a resync in the wrong direction can overwrite them. Don't accept a new certificate to clear a mismatch until both system owners have confirmed its fingerprint another way.

1. Contact your incident lead, backup team and Dell Support.
2. Record the exact error, both systems, the replication direction, and when each copy was last known to be good.
3. Work out which copy is right, and protect any backups that exist on only one system.
4. Agree on a Dell-supported plan, including how to undo it, before anyone changes replication.

*This is a general safety rule, not a Dell procedure. We don't have the Dell guide for this section yet, so follow the Dell guide for your exact DD OS version.*

## Replication is falling behind

- Check for errors: `replication status`
- Check the network between the two systems
- Ask whether more data than usual was backed up
- Ask whether someone set a speed limit on replication

## Backup software can't sign in

- Check that DD Boost is running: `ddboost status`
- From the backup server, test TCP 111, 2049 and 2052. See [Ports](../architecture/ports.md#verify)

!!! danger "Don't reset the DD Boost password or restart DD Boost to fix a login error"
    The old block changed the password **in the same block as its checks**. If someone pasted the whole block, check whether the password was changed. **Several backup systems may use the same account, so changing its password could stop their backups.** A restart could also interrupt backups or restores that are running.

    1. Don't reset the password, restart DD Boost or recreate the user. Keep the logs.
    2. Ask the backup team which backup systems use the account, and whether its password, user or software was changed recently.
    3. Check what's running, and ask Dell support and the backup software's support team what to do next.
    4. If the password must be changed, plan and approve it with every team that uses the account. Update **every** system, then check that their backups work and have the backup team run a test restore in a safe, separate place.

    This is general safety guidance, not a Dell procedure.

## Space savings have dropped

- Compare with last week: `filesys show compression`
- Ask the backup team about new data. Encrypted and compressed data saves very little
- A first full backup always saves less than later ones

## File system isn't running

**Don't turn it on yourself.** It may have stopped to protect the data. An older version of this page said to turn it on by hand, and that was unsafe advice.

1. Run `filesys status`, `alerts show current` and `disk show state`, and save the results.
2. Tell the backup team that backups will fail.
3. [Contact Dell support](../troubleshooting/escalation.md) straight away.

## A disk has failed

1. Run `disk show state` and `alerts show current`, and save the results.
2. **Don't pull a disk** until Dell has confirmed exactly which one. Removing the wrong one can lose data.
3. Open a Dell support case.

## Slow backups

- Check whether cleaning is running: `filesys clean status`
- Check whether a disk is rebuilding: `disk show state`
- Look for network errors on both sides
- Ask what else is backing up at the same time

## Dell AIOps shows no data

Check the connection in DD System Manager under **Maintenance > Support > Configuration**. See [Integrations](../architecture/integrations.md#dell-aiops-formerly-cloudiq).

---

## Verify

- The original problem is gone and there are no new alerts
- A test backup and a test restore worked

---

## See also

- [Data Domain — Backup & Restore](backup-restore.md)
- [Data Domain — Health Checks](health-checks.md)
- [Data Domain — Diagnostics](../troubleshooting/diagnostics.md)
