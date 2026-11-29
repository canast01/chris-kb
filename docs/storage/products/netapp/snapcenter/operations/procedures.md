---
tags:
  - netapp
  - operations
description: "SnapCenter procedures for changes, backups, restores, clones and backup deletion."
---
# SnapCenter — Procedures

<div class="kb-summary">
SnapCenter procedures for changes, backups, restores, clones and backup deletion.

*Applies to: NetApp SnapCenter 6.2*
</div>

```d2
direction: down

check_jobs_and_recent_backups: "Check jobs and recent backups" {shape: rectangle}
make_one_approved_change: "Make one approved change" {shape: rectangle}
run_and_check_a_test_backup: "Run and check a test backup" {shape: rectangle}
test_a_restore_to_a_safe_location: "Test a restore to a safe location" {shape: rectangle}

check_jobs_and_recent_backups -> make_one_approved_change
make_one_approved_change -> run_and_check_a_test_backup
run_and_check_a_test_backup -> test_a_restore_to_a_safe_location
```

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Change Readiness

- [ ] Each important database and file system has a recent backup, and you've tested a restore
- [ ] No jobs are running
- [ ] You have a recent [repository backup](../backup-restore/#protect-the-snapcenter-repository)
- [ ] Application owners agree to the gap in backups and know when it will end

## Maintenance Window

1. Record the schedules, then pause only the ones affected. Write down who will turn them
   back on.
2. Make the approved change. For upgrades, use [Install & Upgrade](../install-upgrade/).
3. Turn the schedules back on. Run a backup and check its job details.
4. Check the copies on secondary storage too, if you use them.

## Add a Host and Install Plugin

Each plug-in has its own requirements, so check those first. The SQL Server plug-in needs
local administrator rights on the host and **sysadmin** rights in SQL Server. It uses
Microsoft's VDI framework, **not VSS**.

1. Open the required [ports](../../architecture/ports/). Use full host names that the
   server can resolve.
2. Select **Hosts > Managed Hosts > Add**, then follow the guide for your plug-in. For
   SQL Server, use [the requirements](https://docs.netapp.com/us-en/snapcenter/protect-scsql/reference_prerequisites_to_adding_hosts_and_installing_snapcenter_plug_in_for_microsoft_sql_server.html)
   and [the installation steps](https://docs.netapp.com/us-en/snapcenter/protect-scsql/task_add_hosts_and_install_snapcenter_plug_ins_package_for_windows.html).
3. Check the host before you schedule backups:

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
Get-SmHost -IncludePluginInfo $true
```

## Policies and resource groups

Create a policy for your plug-in, then attach it to a resource group with a schedule. Check
how long **both primary and secondary copies** are kept. Retention can delete recovery
points, so ask the application owner to approve it.

## Run and check a backup

Select the resource and back it up, then open **Monitor > Jobs** and check the job details.
A completed job doesn't prove that you can restore from it, so test restores regularly.

## Restore from Backup

!!! danger "A restore can replace newer data"
    Use the [restore steps](../backup-restore/) for your application. Ask its owner to
    confirm the backup and the location **before** you start.

## Clone a Resource

Use a clone to check data or copy files without replacing the original. Clones use storage
space and can contain private data. Restrict who can use each one, and delete it when you
finish. Follow the clone guide for your plug-in.

## Monitor Backup Jobs and Alerts

Use the [daily job check](../scripts/), and test that your alerts reach someone. Don't rely
only on a search for failed jobs. If the scheduler stops, **there may be no failed jobs**.

## Delete a backup

!!! danger "This can remove a recovery point"
    Check the backup ID, its contents, any legal holds, its clones and the secondary
    copies. Get approval from the application owner. Don't use `-Force` to skip the
    prompt. Deleting `snapmirror*` snapshots in ONTAP isn't a substitute.

Use [`Remove-SmBackup`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Remove-SmBackup.html) only after those checks. The old `Remove-SCBackup` and
`Invoke-SCCatalogCleanup` commands aren't in NetApp's reference.

---

## Verify

- The backup, schedules, retention and secondary copies are all as expected
- The [daily job check](../scripts/) returns 0, and you've tested a restore

---

## See also

- [Snapcenter — Health Checks](../health-checks/)
- [Snapcenter — CLI Reference](../cli-reference/)
- [Snapcenter — Common Issues](../../troubleshooting/common-issues/)
