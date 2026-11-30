---
tags:
  - operations
  - srm
  - vmware
description: "How to back up the Site Recovery Manager (SRM) database, export its settings, and prepare for a safe restore."
---
# SRM — Backup and Restore

<div class="kb-summary">
How to back up the Site Recovery Manager (SRM) database, export its settings, and prepare for a safe restore.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Check that nothing is running" {shape: rectangle}
s2: "Back up one site at a time" {shape: rectangle}
s3: "Export the configuration" {shape: rectangle}
s4: "Store copies securely" {shape: rectangle}
s5: "Test a restore away from production" {shape: rectangle}
s6: "Get help before a real restore" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

These steps use Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), plus general safety advice. Get approval for changes at
**both sites**.

!!! danger "Back up the database before every update or upgrade"
    Broadcom says that without a database backup, a failed upgrade **loses all SRM data**.
    A snapshot, vCenter backup or configuration export **doesn't replace it**.

| Backup | What it's for |
|---|---|
| **Database backup** | Restoring the SRM database. Make one at **each site** |
| **Configuration export** | Moving settings to a **clean** SRM installation |
| **Recovery records** | Helping people during an outage. These don't restore SRM |

Keep them away from both sites' SRM servers. They can include sensitive details, so limit
who can open them. Keep copies that people can reach **when the protected site is down**.

## Back Up the Database

!!! warning "SRM is unavailable while its service is stopped"
    Don't count on SRM for a recovery at that site until it's running again. Agree what
    you'll do if there's an outage, and back up **one site at a time**.

1. Make sure no recovery, test, cleanup or reprotect is running at **either site**.
2. Sign in to the appliance management page as `admin`. Under **Services**, stop the SRM
   service.
3. On the appliance, run `pg_dump`. `srmdb` is the database name and the default user. Use
   a new file name each time, so you don't replace an older backup:

```text
/opt/vmware/vpostgres/current/bin/pg_dump -Fc --username=srmdb srmdb > <new-backup-file>
```

4. Check that the command succeeded and the file isn't empty. This **doesn't prove** it can
   be restored. Copy it to secure storage, and compare the checksums of both copies.
5. Before an upgrade, keep the service stopped until you reach the right step in the guide
   for your version. Otherwise, start the service again. Then check the site pair,
   protection groups and plans from **both sites**.

Don't put the database password in a command, script or ticket. Test a restore on a system
that **can't reach production**.

## Export the Configuration

The export includes **protection groups, recovery plans**, mappings, placeholder
datastores, advanced settings and array managers.

1. Make sure the site pair is working, with SRM running at **both sites**.
2. Go to **Site Recovery** > **Open Site Recovery**. Select the site pair, then **View
   Details**.
3. In **Summary**, select **Export/Import SRM Configuration** > **Export** > **Download**.
   In 9.1, it's called **Export/Import Protection and Recovery Configuration**.
4. Check the date, size and site names. Store it securely, and make a new export after
   every change.

## Keep Recovery Records

Keep a list that people can use **without vCenter or SRM**. Include the VMs, the order to
start them, networks, app owners, custom steps, who approves a recovery, and key contacts.
Keep passwords in your password vault, and make sure you can open it during an outage.

## Restore SRM

!!! danger "Get help before you restore or rebuild SRM"
    Restoring can **replace newer SRM data**. Don't delete the old appliance, database or
    vCenter registration. Check which VM copies are running at **both sites**, then
    contact your incident lead and Broadcom Support.

1. Save logs from both sites, the latest database backups and the latest exports.
2. Work out whether you need a database restore or a clean installation, and agree the
   plan with Support. Use the guide's steps for your version. **Restoring to the same
   appliance uses different options.**
3. To import an export, you need a **clean SRM installation**. Connect it to the same
   vCenter, or one with the **same inventory**.
4. If you use vSphere Replication, **import its configuration first**.
5. Don't start a real recovery to check the result. Check both sites, get approval, then
   use the [safe test steps](procedures.md#safe-recovery-test).

See Broadcom's [export and import rules for 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/overview/exporting-and-importing-site-recovery-manager-configuration-data.html).

## vSphere Replication

Use Broadcom's backup steps for your version. Don't rely on an appliance snapshot or OVF
export. Follow the [vSphere Replication guide](../../vsphere-replication/operations/backup-restore.md).

---

## See also

- [SRM — Procedures](../procedures/)
- [VMware SRM — Common Issues](../../troubleshooting/common-issues/)
- [SRM — Health Checks](../health-checks/)

## Verify

- Each site has a recent SRM database backup and configuration export
- Secure copies can be reached if the protected site is down
- A restore has been tested away from production
- SRM is running, and the site pair, groups and plans are healthy at **both sites**
- Don't start a recovery just to check a backup
