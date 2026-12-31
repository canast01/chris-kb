---
tags:
  - commvault
  - operations
description: "Common Commvault tasks: add servers and machines, jobs, copies, plans, retention, storage, MediaAgents, removing servers and planned work."
---
# Commvault — Procedures

<div class="kb-summary">
How to do the common tasks, one by one.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
a: "Look at\nthe state"
b: "Change\none thing"
c: "Test it"
d: "Write it down"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Commvault role with the right to change the thing
- **Changes:** **most tasks here change something.** A task that can lose data has its own warning
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Add a Server or Machine

**A server:** **Protect > Files > Add server**. Choose the plan. Start one backup, and restore one file. More: [Add a file server](https://documentation.commvault.com/11.44/software/adding_additional_server_for_file_system.html).

**A virtual machine:** normally, do nothing. The rule of the VM group finds it. To check: **Protect > Virtual machines > VM groups**, open the group, and look at the **Content** tab.

**Leave a machine out:** use a filter on the same tab. Write down why. More: [Filters](https://documentation.commvault.com/11.44/software/filter_virtual_machines_from_backups.html).

## Jobs

**Monitor > Jobs** shows them all. In the menu of a job:

| Action | What it does |
|---|---|
| Suspend | Stops it for now. **It never goes on by itself** |
| Resume | It goes on |
| Kill | Ends it. For some kinds of data, what is already saved can be restored |
| Send logs | Collects the logs for support |

More: [Kill a job](https://documentation.commvault.com/11.44/commcell-console/killing_jobs.html).

**No backups at certain hours:** set a [blackout window](https://documentation.commvault.com/11.44/software/creating_blackout_window.html). Jobs then wait, and start afterwards.

## Copies

**Copy to the second storage now:**

1. **Manage > Plans**, and open the plan
2. **Storage policies** tab, **Run auxiliary copy**

More: [Run a copy](https://documentation.commvault.com/11.44/software/performing_auxiliary_copy_operation_on_demand_for_backup_destination.html).

**The first storage is lost:** turn the second copy into the first one.

1. **Manage > Plans**, and open the plan
2. **Storage policies** tab, menu of the second copy, **Convert to primary**
3. Choose **Synchronize and convert**, if the old storage still answers

!!! danger "*Convert immediately* ends all jobs of this plan"
    Data that isn't copied yet can be lost. If the second copy is in the cloud, reading it can cost money. See [Promote a copy](https://documentation.commvault.com/11.44/software/promoting_secondary_copy_to_primary_copy.html).

## Plans and Retention

A change to a plan hits **everything** that uses it. So look first how many servers that is.

- **Keep longer:** no danger, but it needs space
- **Keep shorter:** **old backups disappear at the next cleaning, at 12:00.** Get a written OK from the owner of the data
- A locked copy can only be made longer

More: [Data aging](https://documentation.commvault.com/11.44/software/data_aging_for_server_plans.html).

## Storage

**It's getting full:**

1. Is the *Data Aging* job running each day without an error?
2. Are there old backups that stay because no new full backup comes? See [Retention](../../architecture/how-it-works/index.md#when-data-disappears)
3. Look for one server that suddenly saves much more. **That can be an attack:** encrypted data can't be deduplicated
4. Then add storage

**Don't delete files in the storage folders by hand.** Other backups use the same blocks.

**Check a storage folder:** open the storage, **Backup locations**, menu, **Validate**. More: [Validate](https://documentation.commvault.com/11.44/software/validating_mount_path.html).

## Work on a MediaAgent

1. **Manage > Infrastructure > MediaAgents**, and open it
2. Turn on **Maintenance mode**. Its jobs then wait, until another MediaAgent takes them
3. Wait until nothing runs on it
4. Do your work. Restart the server if you need to
5. Turn maintenance mode **off**. People often forget this
6. Run **Check readiness**, and one backup

More: [Maintenance mode](https://documentation.commvault.com/11.44/software/putting_mediaagent_into_maintenance_mode.html).

**Remove one for good:** read the *MediaAgent Deletion Impact* report first. More: [Retire a MediaAgent](https://documentation.commvault.com/11.44/software/retiring_mediaagent.html).

## Restart Services

**Manage > Infrastructure > Servers**, menu of the server, **Restart services**. **Jobs on that server are interrupted.** More: [Restart services](https://documentation.commvault.com/11.44/software/restarting_services_on_file_server_or_server.html).

## Remove a Server

1. Ask the owner how long the old backups must stay. Get it in writing
2. **Manage > Infrastructure > Servers**, menu, **Retire**
3. If it has backups, they stay until their time is over. You can still restore

**You can't undo this.** To protect the server again, add it as a new one. More: [Retire a server](https://documentation.commvault.com/11.44/software/retiring_server.html). For a whole vCenter: [Retire a hypervisor](https://documentation.commvault.com/11.44/software/retire_delete_hypervisors.html).

## A DR Backup Now

Before each big change: **Manage > Maintenance > DR backup (Daily)**, then **Run job**, **Full**. Wait for *Completed*. More: [DR backup](https://documentation.commvault.com/11.44/software/performing_disaster_recovery_dr_backup.html).

## Planned Work: a Checklist

- [ ] A DR backup from today is complete, and is on the share
- [ ] Nobody needs a restore in this time
- [ ] No important job runs
- [ ] After the work: services, MediaAgents, one backup, one restore
- [ ] Write down what you did

## See also

- [Plans](../plans/index.md)
- [Backup and Restore](../backup-restore/index.md)
- [Health Checks](../health-checks/index.md)
- [Install and Upgrade](../install-upgrade/index.md)
