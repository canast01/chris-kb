---
tags:
  - commvault
  - operations
description: "Protect SQL Server, Oracle, Kubernetes, Microsoft 365, Active Directory, Entra ID and Salesforce with Commvault: what is saved, what is not, and how to restore."
---
# Commvault — Workloads

<div class="kb-summary">
What Commvault saves for each kind of system, what it leaves out, and what to test.

*Applies to: Commvault 11.44 LTS*
</div>

```d2
direction: down
q: "What do you protect?"
d: "Databases:\nSQL Server, Oracle"
k: "Kubernetes"
m: "Microsoft 365,\nSalesforce"
i: "Active Directory,\nEntra ID"
l: "Log backups"
n: "All namespaces"
r: "Retention for\ndeleted items"
f: "Restore test\nof one object"
q -> d -> l
q -> k -> n
q -> m -> r
q -> i -> f
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, read in December 2026. **Nothing was run on a real CommCell.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** a role with backup rights in Commvault, and an administrator of the system that you protect
- **Changes:** a backup doesn't change your data. **A restore in place overwrites it**
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

Files and VMware machines are in [Backup and Restore](../backup-restore/index.md).

## The Same Steps for Each System

1. Check that your version is supported
2. Run the setup in Command Center. It makes the plan and adds the server
3. Run one backup
4. **Restore one thing, to another place**
5. Only then add the others

## Databases in Virtual Machines

A backup of the whole machine may not be enough for a database. There are two ways:

| Way | How it works | Use it when |
|---|---|---|
| **Application-aware** | The backup of the machine also starts the backup of the database | Your hypervisor and database are supported together |
| **Agent-based** | The database has its own backup, separate from the machine | The first way isn't supported, or you need more control |

**For application-aware backups:**

- Make a **VM group of its own** for each kind of application
- The plan needs a copy for snapshots, with at least one recovery point
- **Don't leave out disks.** If you do, the backup of the database fails

**To turn it on:** **Protect > Virtual machines > VM groups**, open the group, **Configuration > Options**. Set the backup type to **Application aware**, and choose the login for the machines.

Source: [Applications in virtual machines](https://documentation.commvault.com/11.44/software/protecting_applications_in_virtual_machines_with_application_aware_and_agent_based_backups.html)

## SQL Server

| | |
|---|---|
| **Backups** | Full, differential, transaction log, block-level and snapshot |
| **Restore to** | The same place, another server or name, files on a disk, or Azure SQL |
| **Rights** | *sysadmin* in SQL Server, for databases in virtual machines |

!!! danger "Check that log backups run"
    An incremental schedule in the plan makes **differential** backups, not log backups. Add a log schedule. See [Schedules](../plans/index.md#schedules).

- **Always On:** for machines, Commvault protects the primary replica
- **One table only:** you need a SQL clone for that. You can't restore a table directly
- **Virtual machines:** after the first good backup, Commvault makes the log schedule by itself. **Check that it's there**

Source: [SQL Server](https://documentation.commvault.com/11.44/software/microsoft_sql_server.html), [SQL Server in virtual machines](https://documentation.commvault.com/11.44/software/protect_microsoft_sql_server_in_vms.html)

## Oracle

| | |
|---|---|
| **Backups** | Full, incremental and logs, with the control file |
| **Restore to** | The latest backup, the current time, a point in time, or a system change number (SCN) |
| **Another server** | Yes, but **with the same operating system** |

**In virtual machines:**

- Only standalone databases
- Keep data and archive logs on **separate volumes**
- **ASM** disk groups don't work with agent-based backups
- **NOARCHIVELOG on Windows:** choose **Offline Database** for this database. Plan the time for it
- **Linux:** the machine needs LVM and the package `psmisc`. The volume group needs free space: the size of the database, plus at least 4 GB

Source: [Oracle](https://documentation.commvault.com/11.44/software/oracle.html), [Oracle in virtual machines](https://documentation.commvault.com/11.44/software/protect_oracle_database_in_vms.html)

## Kubernetes

Commvault talks to the Kubernetes API. It saves the applications, their settings, and the persistent volumes.

**Protect the full cluster.** Commvault calls this *namespace-centric*, and recommends it. If you choose single applications, anything that Commvault doesn't connect with them is left out.

1. **Protect > Kubernetes > Add application group**
2. Choose the cluster, then the plan
3. **Content > Add > Workloads**. Select **only the cluster**, and nothing below it
4. **Submit**, then **Backup**

**To check a group that you have:** open it, and read **Content**. It should say *Full cluster* or *Unprotected Kubernetes applications*. Anything else means single applications.

**What isn't saved:**

- Volumes of the types `emptyDir`, `hostPath` and `local`
- The certificates in `/etc/kubernetes/pki`. **Save these yourself**
- Windows containers

System namespaces, such as `kube-*` and `openshift-*`, are **hidden** at first. The guide names the setting that shows them.

**Restore:** to the same cluster, or to another one with the **same Kubernetes release**. The guide's example is 1.23 to 1.23. So after an upgrade of the cluster, make a new backup soon.

Source: [Kubernetes](https://documentation.commvault.com/11.44/software/protect_kubernetes_workloads.html), [Two ways to protect](https://documentation.commvault.com/11.44/software/namespace_centric_and_application_centric_protection_for_kubernetes.html), [Full cluster group](https://documentation.commvault.com/11.44/software/creating_full_cluster_application_group_for_kubernetes.html), [Restore to another cluster](https://documentation.commvault.com/11.44/software/restoring_kubernetes_namespace_or_cluster_level_entities_out_of_place.html)

## Microsoft 365

Commvault protects Exchange Online, OneDrive, SharePoint Online and Teams. Each has an app in Commvault, and a **Microsoft 365 plan**.

1. Run the setup for the app. **Express** is easier. **Custom** lets you type in the details of the Azure app
2. **Manage > Plans > Create plan > Microsoft 365**. In some menus: *Office 365*
3. Set the retention
4. Add mailboxes, sites, users or teams

!!! warning "The retention in this plan wins"
    For Exchange Online, the Microsoft 365 plan is stronger than the backup plan. If someone asks "how long do we keep mail?", look **here**.

| Setting | Meaning |
|---|---|
| **Retain indefinitely** | No end. For Exchange, the guide says that this doesn't include deleted mails and mails that were moved between folders |
| **Retain deleted items for** | A fixed time for these mails |

**So test it:** delete a mail in a test mailbox, run a backup, and see whether you can restore it.

- **Archive mailboxes** have a setting of their own. Check that it's on, if you use them
- **Mailboxes on legal hold** need a separate policy for the *Recoverable Items* folder

Source: [Microsoft 365](https://documentation.commvault.com/11.44/software/backup_and_recovery_for_microsoft_365_apps.html), [Plan for Exchange Online](https://documentation.commvault.com/11.44/software/create_office_365_plan_for_exchange_online.html), [More options](https://documentation.commvault.com/11.44/software/exchange_online_plan_advanced_options.html), [Setup](https://documentation.commvault.com/11.44/software/complete_office_365_service_catalog_for_exchange_online.html)

## Active Directory

There are two different needs:

| What you need back | The way |
|---|---|
| One user, group or computer | Agent-based backup. It restores single objects |
| The whole directory database | Application-aware backup of the domain controller |
| The whole forest, after an attack | *Forest recovery*, with its own requirements |

- Domain controllers need a **VM group of their own**, and Windows Server 2016 or newer
- **Synthetic full backups aren't supported.** Use full and incremental ones

!!! warning "Passwords aren't in the backup"
    Commvault doesn't save passwords. To keep the last password of a **deleted** user, run Commvault's `adLdapTool.exe` **before the first backup**. It changes the Active Directory schema settings, so ask the owner first. Even then, a user may need a new password.

**Forest recovery** needs DFSR for SYSVOL. Check this on the PDC. The state must be 3, *Eliminated*:

```bash
dfsrmig /getglobalstate
```

Source: [Active Directory in virtual machines](https://documentation.commvault.com/11.44/software/protect_microsoft_active_directory_in_vms.html), [Passwords](https://documentation.commvault.com/11.44/software/preserving_last_password_and_sidhistory_for_deleted_active_directory_objects.html), [Forest recovery](https://documentation.commvault.com/11.44/software/system_requirements_for_active_directory_forest_recovery.html)

## Entra ID

**Saved:** users, groups, roles, app registrations, enterprise applications, Conditional Access, and Intune policies. The connections between them are saved too, such as group members.

- You can restore only **to the same tenant**
- Without the right Microsoft license, **some attributes aren't saved**
- **Custom setup:** a Conditional Access policy for the Commvault app is mandatory

!!! danger "This app is very powerful"
    It can change users, roles and Conditional Access. Whoever controls it can control your tenant. Limit where it can sign in from, and watch its sign-ins.

Source: [Entra ID](https://documentation.commvault.com/11.44/software/granular_recovery_for_azure_active_directory_standard_edition.html), [Setup](https://documentation.commvault.com/11.44/software/getting_started_with_azure_active_directory_application.html), [Rights of the app](https://documentation.commvault.com/11.44/software/permissions_required_for_configuring_azure_ad.html)

## Salesforce

**Saved:** standard and custom objects, files, attachments and documents. **Metadata only if you turn it on.**

**Restore:** all records of an object, single records, metadata, or data for a sandbox.

- **Run an incremental backup each day.** Salesforce keeps the list of changes for only 30 days
- Run a full backup each month, or each quarter
- With Commvault software, you need a SQL Server or PostgreSQL database for the local copy. For SQL Server, use the *Simple* recovery model
- Backups use your Salesforce API calls. Watch the limit

Source: [Salesforce](https://documentation.commvault.com/11.44/software/salesforce.html), [Setup](https://documentation.commvault.com/11.44/software/getting_started_with_salesforce.html), [Advice](https://documentation.commvault.com/11.44/software/salesforce_data_protection_best_practices.html)

## What to Test

| System | Test |
|---|---|
| SQL Server, Oracle | Restore to a point in time **between two backups**, on a test server |
| Kubernetes | Restore one namespace under another name |
| Microsoft 365 | Restore a deleted mail and a deleted file |
| Active Directory | Restore a deleted test user, and sign in |
| Entra ID | Restore a deleted test group, and look at its members |
| Salesforce | Restore one record into a sandbox |

## See also

- [Plans](../plans/index.md)
- [Backup and Restore](../backup-restore/index.md)
- [Cyber Resilience](../../security/cyber-resilience/index.md)
