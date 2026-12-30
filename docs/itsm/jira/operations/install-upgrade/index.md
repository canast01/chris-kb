---
tags:
  - jira
  - operations
  - upgrade
search:
  boost: 1.5
description: "Upgrade Jira Data Center safely: choose a version, check apps, back up, upgrade with or without downtime, build the index and roll back."
---
# Jira — Install and Upgrade

<div class="kb-summary">
Upgrade Jira Data Center safely, with a way back.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "Check apps\nand platform"
b: "Practice on a\ntest copy"
c: "Back up"
d: "Upgrade"
e: "Check"
r: "Roll back"
a -> b
b -> c
c -> d
d -> e
e -> r: "if it fails"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** system admin in Jira, root on all nodes, admin on the database
- **Changes:** all of Jira. A big upgrade stops it for everyone. Use a change window
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

For a new installation, see [Initial Deployment](../../deploy/index.md).

## Which Way?

| From → to | How | Downtime |
|---|---|---|
| Inside one main version, such as 11.3.9 → 11.3.15, on a cluster | [Node by node](#upgrade-without-downtime) | No |
| To a new main version, such as 10.3 → 11.3 or 11.3 → 12.0 | [Stop all nodes](#upgrade-with-downtime) | **Yes** |
| One node only | [Stop it](#upgrade-with-downtime) | Yes |

!!! warning "The installer can't upgrade Jira 10 or later"
    From Jira 10, use the **archive** (`.tar.gz`). The steps are below.

## Before Every Upgrade

1. Choose the version: [Release Notes](../../release-notes.md). Read the upgrade notes of **every** version between yours and the new one
2. Check Java, database and system: [Supported platforms](https://confluence.atlassian.com/adminjiraserver/supported-platforms-938846830.html)
3. Check the apps: **Manage apps > Jira update check**. One important app without support can stop the whole plan
4. Look at **System > Troubleshooting and support tools**, and repair what is red
5. Practice all steps on a [test copy](../backup-restore/index.md#test-the-backup), and measure the time. Building the index can take hours
6. Write down your changes in `server.xml`, `setenv.sh`, `web.xml` and `jira-config.properties`
7. Make a [backup](../backup-restore/index.md). For a big upgrade, stop Jira first, so that nothing is lost if you go back

!!! danger "No backup, no upgrade"
    The upgrade changes the database. Without a backup from **before** the upgrade, there's no way back.

## Upgrade With Downtime

**1. Stop Jira on all nodes**, and show a maintenance page at the load balancer.

```bash
sudo systemctl stop jira      # or: sudo /etc/init.d/jira stop
pgrep -u jira -af java        # must show nothing
```

**2. Make the backup.** See above.

**3. On one node, unpack the new version** in a new folder. Don't touch the old one.

```bash
sudo mkdir /opt/atlassian/jira-<new_version>
sudo tar -xzf atlassian-jira-software-<new_version>.tar.gz \
  -C /opt/atlassian/jira-<new_version> --strip-components=1
```

**4. Set it up**

- Set `JIRA_HOME` to the **existing** local home
- Enter your changes by hand in the new `server.xml` and `setenv.sh`. **Don't copy the old files.** The new version may need other settings in them
- MySQL or Oracle: put the right driver in `lib`
- Own certificates: add them to the Java of the new version
- Jira's user must be able to write only to `logs`, `temp` and `work`
- Point the service to the new folder

**5. Optional: build the index later.** If you'll also upgrade apps, one index build is enough. Add this to `jira-config.properties` in the local home:

```properties
upgrade.reindex.allowed=false
```

Remove the line after the upgrade.

**6. Start this node**, and watch the log:

```bash
sudo systemctl start jira
sudo tail -f /var/atlassian/application-data/jira/log/atlassian-jira.log
```

**7. Upgrade the apps** in **Manage apps**. Then build the index, if you turned it off: **System > Indexing > Full re-index**. Until it's ready, search shows too little.

**8. Check this node** ([Verify](#verify)). Then copy the new folder to the other nodes. Set `JIRA_HOME` there, and start them **one after the other**.

Full guide: [Atlassian](https://confluence.atlassian.com/adminjiraserver/upgrading-jira-data-center-manual-938846951.html).

## Upgrade Without Downtime

This works only on a cluster, inside **one main version**. The other nodes must be able to carry the load.

1. Do the steps in [Before Every Upgrade](#before-every-upgrade), with the backup
2. **Applications > Jira upgrades > Put Jira into upgrade mode**
3. Take one node out of the load balancer, and wait until people have left
4. Stop it. Upgrade it like in steps 3, 4 and 6 above. Start it
5. Check that it's ACTIVE in **System > Clustering**. Put it back in the load balancer
6. Do the same with each other node. **Always wait** until the last one is ACTIVE
7. Test. Until now you can still cancel
8. **Finalize upgrade.** Upgrade the apps **after** this

!!! warning "After Finalize, only a restore brings you back"
    Before it, choose **Cancel upgrade**, and install the old version again on the nodes that you changed.

Don't leave the cluster in upgrade mode for days, and don't change settings during it. Full guide: [Atlassian](https://confluence.atlassian.com/adminjiraserver/upgrading-jira-data-center-with-zero-downtime-938846953.html).

## Roll Back

After an upgrade with downtime, or after *Finalize*:

1. Stop Jira on **all** nodes
2. [Restore](../backup-restore/index.md#restore) the database **and** the shared home from the same backup
3. Point the service to the old folder again. That's why you kept it. Put back the old local home files too
4. Start one node, build the index, check it, and start the others

!!! danger "Never start the old version with the new database"
    Everything that people entered after the backup is lost. Decide early: after a day of work, going back is expensive.

## Verify

```bash
curl -s https://jira.example.com/status      # {"state":"RUNNING"}
```

- [check-jira.sh](../scripts/index.md#check-jira) shows no problem: all nodes ACTIVE, the same version, a full index
- **Manage apps**: no app is disabled or without a license
- Sign in, search, open an attachment, change a ticket, get a mail
- The line `upgrade.reindex.allowed=false` is gone
- Delete the old folder and database only after some weeks

## See also

- [Backup and Restore](../backup-restore/index.md)
- [Release Notes](../../release-notes.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
