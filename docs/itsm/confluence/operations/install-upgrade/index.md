---
tags:
  - confluence
  - operations
description: "Upgrade Confluence Data Center safely: choose the path, check apps and database, back up, upgrade with or without downtime, and go back."
---
# Confluence — Install and Upgrade

<div class="kb-summary">
How to upgrade Confluence, with or without downtime, and how to go back.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Choose the\nversion"
b: "Test on a\ncopy"
c: "Back up"
d: "Upgrade"
e: "Check"
f: "Go back"
a -> b
b -> c
c -> d
d -> e
e -> f: "if it fails"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root on every node, and a Confluence system administrator
- **Changes:** the program, the database and the index. **The only way back is your backup**
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

For a new server, see [Initial Deployment](../../deploy/index.md).

## 1. Choose the Path

| You have | Go to |
|---|---|
| 5.0 to 7.11 | 7.19.x first, then the next line |
| 7.12 to 10.2.12 | The newest **10.2.x** first, then 11 |
| 10.2.13 or later | 11 directly |

Take the newest bug fix version of your target. See [Release Notes](../../release-notes.md#which-version-to-run).

### With or Without Downtime?

| Upgrade | Without downtime (*rolling*)? |
|---|---|
| Bug fix, such as 10.2.20 to 10.2.23 | Yes, on a cluster |
| The next feature version, such as 10.1 to 10.2 | Yes, on a cluster |
| A new main version, such as 10.2 to 11 | No |
| **Any version to 11.1** | **No.** Atlassian says so in the release notes |

## 2. Check Before You Start

- **Plan your upgrade** and **Troubleshooting and support tools**, both in General Configuration. Repair what they report
- **Manage apps > Confluence Update Check.** Every app that you need must work with the new version
- License: software maintenance must still be valid
- Database and Java: see [Supported Platforms](https://confluence.atlassian.com/doc/supported-platforms-207488198.html). **Upgrade the database first** if the new Confluence doesn't support it
- Read the upgrade notes of the new version and of all versions between
- For version 11: the attachments must already be in the `v4` layout, and custom HTML and layouts will be locked

## 3. Test on a Copy

Restore your backup on a separate server, and upgrade that one first. Before you start the copy:

- It must use **its own database and its own folders**. Check `confluence.cfg.xml` in the local **and** the shared home
- It must not send mail. Add this to `CATALINA_OPTS` in `<install>/bin/setenv.sh`:

```text
-Datlassian.mail.senddisabled=true -Datlassian.notifications.disabled=true
```

- It should not reach real systems: turn off webhooks and application links, or block them in the firewall

Atlassian's page still has SQL commands for the table `BANDANA`. In version 11 that table doesn't exist any more.

## 4. Back Up

Make a [full backup](../backup-restore/index.md), and check it. Also copy the program folder. Keep all of it until the new version has run well for some days.

## Upgrade with Downtime

1. Tell people when it starts. **Read-only mode** (General Configuration > Maintenance) shows a message and stops changes by people. Scheduled jobs can still write
2. Stop Confluence on **all** nodes. Also stop a separate Synchrony cluster
3. Make the last backup now
4. On node 1, run the installer, and choose **Upgrade an existing installation**:

    ```bash
    sha256sum atlassian-confluence-<version>-x64.bin
    chmod u+x atlassian-confluence-<version>-x64.bin
    sudo ./atlassian-confluence-<version>-x64.bin
    ```

5. Put your own settings into the **new** files: `conf/server.xml` and `bin/setenv.sh`. **Don't copy the old files over the new ones**, and never copy an old `context.xml` to 11.1
6. Start node 1, and follow the log until it's finished:

    ```bash
    tail -f /var/atlassian/application-data/confluence/logs/atlassian-confluence.log
    ```

7. [Check](#verify) node 1. Only then upgrade and start the other nodes, **one after the other**

If you use the `.tar.gz` file: unpack it into a **new** folder, and set `confluence.home` in `confluence/WEB-INF/classes/confluence-init.properties`. For MySQL or Oracle, also copy the database driver to `confluence/WEB-INF/lib`.

## Upgrade Without Downtime

Only for a cluster, and only for the versions in the table above.

1. **General Configuration > Rolling upgrades**: turn on **Upgrade mode**
2. Choose the node with the fewest tasks and people. Stop it the normal way: `sudo /etc/init.d/confluence stop`. Wait until the page shows it as offline
3. Upgrade this node, as in steps 4 and 5 above. Start it, and wait for **Active**
4. Sign in on this node, and look at its log. **Until you finalize, you can still go back**
5. Do the same with each other node
6. The status becomes *Ready to finalize* or *Ready to run upgrade tasks*. Select the button. Wait for **Stable**

Finish this on the same day. Some tasks wait while upgrade mode is on. A separate Synchrony cluster needs its own upgrade.

Sources: [which versions](https://confluence.atlassian.com/doc/upgrade-confluence-without-downtime-1027127923.html), [steps](https://confluence.atlassian.com/doc/upgrade-a-confluence-cluster-manually-without-downtime-1027127924.html).

## Verify

- **System Information** shows the new version, and **Clustering** shows all nodes
- `https://confluence.example.com/status` says `RUNNING`
- Open, change and search for a page. Open an attachment
- Edit a page with two people. **Collaborative editing** shows Synchrony as running
- Your most important apps and macros work
- The log has no new errors
- [check-confluence.sh](../scripts/index.md#check-confluence) ends with exit code 0

## If It Fails

!!! danger "Don't start again, and don't start the old version"
    After a failed upgrade, Atlassian says: **restore the backup first**. The database may be half changed. The old page told you to change tables by hand. It even used a table of Jira. Never do that.

1. Save the logs
2. Stop all nodes
3. Restore the database, the home folders and the old program folder. See [Backup and Restore](../backup-restore/index.md#restore-everything)
4. Start one node, and check it
5. Find the cause on the test system before you try again

During a rolling upgrade, before you finalize: put the old version back on the upgraded nodes, one after the other, and turn off upgrade mode.

Sources: [upgrade guide](https://confluence.atlassian.com/doc/upgrading-confluence-manually-255363437.html), [upgrade matrix](https://confluence.atlassian.com/doc/confluence-upgrade-matrix-960695895.html).

## See also

- [Release Notes](../../release-notes.md)
- [Backup and Restore](../backup-restore/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
