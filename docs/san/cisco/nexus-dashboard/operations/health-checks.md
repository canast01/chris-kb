---
tags:
  - san
  - operations
description: "A daily, weekly and monthly routine for Nexus Dashboard: cluster, fabrics, alerts, backups, certificates and security notices."
---
# Cisco Nexus Dashboard — Health Checks

<div class="kb-summary">
What to check each day, week and month.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
d: "Daily:\ncluster, fabrics,\nbackup"
w: "Weekly:\nadvisories,\nswitches, limits"
m: "Monthly:\ntest alert,\naccess, updates"
d -> w -> m
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** an Observer, and the `rescue-user` password for the commands
- **Changes:** nothing here changes a setting, unless a step says so
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## Run This Routine

**1. The cluster.** On each node, as `rescue-user`:

```bash
acs health
acs show nodes
acs ntp show
```

Good: `All components are healthy`, and all nodes are there.

**2. The fabrics.** In **Manage > Fabrics**, look at the anomaly level of each one. Our [script](scripts.md) can do this for you.

**3. The two sides.** Compare fabric A with B. The same devices should be online in both.

**4. The backup.** In **Admin > Backup and Restore**, the newest one worked, and is less than 24 hours old.

## Each Week

- [ ] Read new **advisories**. They show security holes and old hardware
- [ ] Read the anomalies that someone acknowledged. Are they still harmless?
- [ ] No **scale** anomaly. It means that the cluster reached its limit
- [ ] All switches can be reached, and their time is right
- [ ] The backup file is really on the other system

## Each Month

- [ ] [Send a test alert](alerts.md#send-alerts), and check that it arrives
- [ ] Remove accounts of people who left
- [ ] Look for new versions, and [Cisco security advisories](https://sec.cloudapps.cisco.com/security/center/publicationListing.x)
- [ ] No certificate ends in the next 90 days. From 4.2.1, it warns you itself

## Twice a Year

- [ ] Restore a backup to a separate test cluster
- [ ] Practise what you do when a node fails

## If Something Is Wrong

| You see | Go to |
|---|---|
| `acs health` lists a problem | [Common Issues](../troubleshooting/common-issues.md) |
| A node is missing | [Replace a failed node](procedures.md#replace-a-failed-node). **Don't restart another one** |
| Fabric A and B differ | [Fabric Health](fabric-health.md) |
| The backup failed | [Backup and Restore](backup-restore.md). Fix it today |

## Verify

- You wrote down the date, the result and your name
- Every problem has a ticket and an owner

## See also

- [Alerts](alerts.md)
- [Scripts](scripts.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
