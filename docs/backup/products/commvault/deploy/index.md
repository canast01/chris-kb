---
tags:
  - commvault
  - deployment
description: "Install Commvault 11.44 on Linux: CommServe, storage, plan, VMware access node, first backup, first restore, and the DR backup."
---
# Commvault — Deploy

<div class="kb-summary">
From an empty server to the first tested restore.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
a: "1. Prepare"
b: "2. CommServe"
c: "3. Storage\nand plan"
d: "4. VMware"
e: "5. Restore\ntest"
f: "6. Secure"
a -> b -> c -> d -> e -> f
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root on the new Linux server. An account for the Commvault download. For VMware, someone who can make a role in vCenter
- **Changes:** this installs a new system. It changes nothing on the servers that you protect, until you install agents there
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## 1. Prepare

- [ ] **Release:** 11.44, the long-term release. See [Release Notes](../release-notes.md)
- [ ] **Operating system:** RHEL 8.2 to 10.1, or Rocky Linux 8.9 to 10.1, 64-bit. New main servers on Windows are [deprecated](https://documentation.commvault.com/11.44/software/deprecation_notice_for_commvault_control_plane_installations_on_windows.html)
- [ ] **Size:** see [the table](../architecture/design-standards/index.md#size-of-the-commserve). A small one has 4 cores, 24 GB of memory and 100 GB of disk
- [ ] **Processor:** it must offer AVX. Test it:

    ```bash
    grep -c -w avx /proc/cpuinfo
    ```

    `0` means: no AVX. On a virtual machine, change the CPU setting of the host or cluster

- [ ] **Names:** the full name of the server works in DNS, forwards and backwards. Don't change the name later
- [ ] **Time:** all servers use the same time source
- [ ] **Firewall:** [the ports are open](../architecture/ports.md)
- [ ] **fapolicyd:** if your Linux uses it, it must allow the installer

**Keep the CommServe outside** the vCenter and the storage that it protects, if you can. Then one failure doesn't take both.

## 2. Install the CommServe

1. Download the Linux package from Commvault's portal to the new server. Unpack it
2. In its folder, as root:

    ```bash
    ./cvpkgadd
    ```

3. Choose the packages: CommServe, MediaAgent, and the access node. In a bigger setup, put the MediaAgent on its own server
4. Choose a long password for the administrator. Save it in your vault
5. When it's done, look at the services:

    ```bash
    commvault -all list
    ```

6. Open `https://commandcenter.example.com/commandcenter/`. Replace the certificate with one from your own CA

New installations keep their programs in `/opt/commvault`, and data in `/var/opt/commvault`. More: [Install on Linux](https://documentation.commvault.com/11.44/software/install_commvault_platform_on_linux.html).

<!-- video-link -->
!!! tip "Video"
    [:fontawesome-brands-youtube: How to Install Commvault Software](https://www.youtube.com/watch?v=sip-YLCcgeg){ .md-button }
    The screens can differ from yours.
<!-- /video-link -->

## 3. Storage and Plan

**Core Setup** in Command Center leads you through this. You can also do it by hand.

**Disk storage:**

1. **Manage > Storage > Disk > Add**
2. Name, MediaAgent, and the folder or share for the backups
3. Turn on **Use deduplication**. Choose a folder for the database on a fast SSD

More: [Disk storage](https://documentation.commvault.com/11.44/software/configuring_disk_storage.html).

**Second copy:** **Manage > Storage > Cloud > Add**, or disk storage at another site. More: [Cloud storage](https://documentation.commvault.com/11.44/software/configuring_cloud_storage.html).

**Plan:**

1. **Manage > Plans > Create plan**, for servers. In a newer menu: **Policy > Plans**
2. Give it a name. Add the storage, and how long to keep the data
3. Add the second copy
4. Choose how often it runs, then **Save**

More: [Create a plan](https://documentation.commvault.com/11.44/software/creating_backup_plan.html).

## 4. Connect vCenter

**Make the role first.** Commvault has a script for it, `CreateCVRole.ps1`. It needs PowerCLI. See [Create the permissions](https://documentation.commvault.com/11.44/software/create_vmware_permissions_for_commvault_using_powershell_script.html). Give the role to a separate account, not to an administrator.

**Then add vCenter:**

1. **Explore > Service catalog > Virtual machines > Configure > VMware vCenter > Add vCenter**
2. Name of the vCenter, and the account from above
3. **Access nodes:** automatic, or the ones in the same site. An access node needs 100 GB free, and Linux 8 or 9, or Windows Server 2016 to 2025
4. Make a **VM group**. Use rules or tags, so that new machines come in by themselves
5. Choose the plan

!!! warning "Certificate warning?"
    Don't skip the check. Add the CA certificate of your vCenter to the access node. On Linux, it goes into the system's list of trusted CAs. Commvault explains it in [Configure backups for vSphere](https://documentation.commvault.com/11.44/software/configure_and_validate_backups_for_vmware_vsphere_vms.html).

!!! warning "An empty VM group can look successful"
    With **Allow empty content**, a job is good even when it found no machine. After you change a rule, look at the **number of machines** in the job.

**For a server without VMware:** **Protect > Files > Add server**. More: [Add a file server](https://documentation.commvault.com/11.44/software/adding_additional_server_for_file_system.html).

## 5. First Backup and Restore

1. Start a backup of one small machine
2. **Monitor > Jobs:** wait for *Completed*
3. Restore the machine **to a new name**, without network. See [Restore a VMware machine](../operations/backup-restore/index.md#restore-a-vmware-machine)
4. Start it, and sign in
5. Restore one file too

**A backup without a restore test is only a hope.**

## 6. Before You Go Live

- [ ] **DR backup:** it runs each day, and goes to a share in another place, and to the cloud. See [Recover the CommServe](../operations/backup-restore/index.md#recover-the-commserve)
- [ ] **Two-factor** is on. See [Authentication](../security/authentication/index.md)
- [ ] The second copy is [locked](../security/hardening/index.md#locked-copies)
- [ ] Encryption is on, and the keys are safe. See [Encryption](../security/encryption/index.md)
- [ ] Alerts go to your team, and one test alert has arrived
- [ ] The [health check](../operations/health-checks/index.md) runs each day

## See also

- [Design Standards](../architecture/design-standards/index.md)
- [Hardening](../security/hardening/index.md)
- [Procedures](../operations/procedures/index.md)
