---
tags:
  - deployment
  - netapp
search:
  boost: 1.5
description: "How to plan a SnapCenter installation and check your first backup and restore."
---
# SnapCenter — Initial Deployment

<div class="kb-summary">
How to plan a SnapCenter installation and check your first backup and restore.

*Applies to: NetApp SnapCenter 6.2*
</div>

```d2
direction: down

choose_standalone_or_ha: "Choose standalone or HA" {shape: rectangle}
check_versions_size_and_ports: "Check versions, size and ports" {shape: rectangle}
install_snapcenter_server: "Install SnapCenter Server" {shape: rectangle}
add_source_and_secondary_storage: "Add source and secondary storage" {shape: rectangle}
add_a_host_and_its_plug_in: "Add a host and its plug-in" {shape: rectangle}
create_a_policy_and_resource_group: "Create a policy and resource group" {shape: rectangle}
run_and_check_a_backup: "Run and check a backup" {shape: rectangle}
test_a_restore_to_a_safe_location: "Test a restore to a safe location" {shape: rectangle}

choose_standalone_or_ha -> check_versions_size_and_ports
check_versions_size_and_ports -> install_snapcenter_server
install_snapcenter_server -> add_source_and_secondary_storage
add_source_and_secondary_storage -> add_a_host_and_its_plug_in
add_a_host_and_its_plug_in -> create_a_policy_and_resource_group
create_a_policy_and_resource_group -> run_and_check_a_backup
run_and_check_a_backup -> test_a_restore_to_a_safe_location
```

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

## Prerequisites

- **High availability:** decide **before** you install, because you can't switch a
  standalone server to NLB later. See [How It Works](../architecture/how-it-works/).
- **Server:** use a supported Windows or Linux version. NetApp lists at least **4 CPU cores
  and 8 GB of RAM**. Busy systems may need more.
- **Windows sign-in:** the server can be in a domain or a workgroup, but the account needs
  local administrator rights. **Don't change its domain** after you install SnapCenter.
- **Software:** install the .NET and PowerShell versions your SnapCenter version needs.
  SnapCenter stores its data in **MySQL**. NetApp's server requirements don't include SQL Server.
- **Network:** use the [ports page](../architecture/ports/). Don't open 9090 for SnapCenter.

Check the latest details in [NetApp's requirements](https://docs.netapp.com/us-en/snapcenter/install/requirements-to-install-snapcenter-server.html).

## Install SnapCenter Server

Follow NetApp's guide for your version and operating system. Don't use the Windows steps on
Linux. Before you give people access, set up a trusted
[certificate](../security/encryption/) and roles. If you plan to use MFA, agree on and test
a [recovery plan](../security/authentication/#multi-factor-authentication-mfa) first.

## Add ONTAP Storage System

Use [NetApp's permission list](../security/access-control/#ontap-permissions). Add the
source and, if you use one, the destination. See
[NetApp's steps](https://docs.netapp.com/us-en/snapcenter/install/task_add_storage_systems.html).

## Add a host and its plug-in

Check the requirements for your plug-in. For SQL Server, use the
[host steps](../operations/procedures/#add-a-host-and-install-plugin).

## Run and check a backup

1. Create a policy with retention approved by the application owner.
2. Attach it to a resource group and set a schedule.
3. Run a backup and check its details in **Monitor > Jobs**. Check the secondary copy too.
4. Test a restore **without replacing production**. SQL Server can restore to another
   location. Windows file systems can't, so clone the backup instead.
5. [Back up the repository](../operations/backup-restore/#protect-the-snapcenter-repository).

---

## Verify

- A **scheduled** backup has succeeded, not only one you started by hand
- The application owner has checked the test restore or clone
- The [daily job check](../operations/scripts/) uses the right number for `-MinBackupJobs`

---

## See also

- [Snapcenter — Procedures](../operations/procedures/)
- [Snapcenter — Common Issues](../troubleshooting/common-issues/)
- [Snapcenter — How It Works](../architecture/how-it-works/)
