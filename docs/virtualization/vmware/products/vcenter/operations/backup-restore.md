---
tags:
  - operations
  - vcenter
  - vmware
  - vsphere-8
description: "Set up the vCenter file backup, decide between repair and restore, and restore vCenter step by step."
---
# vCenter — Backup & Restore

<div class="kb-summary">
Set up the vCenter file backup, decide between repair and restore, and restore vCenter step by step.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

**If vCenter is down, the VMs go on running**, and HA still restarts them. You can't manage them, and DRS stops. So take the time to do this right.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "vCenter doesn't work"
a: "Disk full or certificate\nexpired: repair it"
b: "Damaged or deleted:\nrestore it"
c: "Turn off the old one"
e: "Stage 1: new appliance,\nsame version"
f: "Stage 2: copy the data"
g: "Check hosts, backup,\nconnected products"
q -> a
q -> b
b -> c
c -> e
e -> f
f -> g
```

## Before you begin

- **Access:** root of the appliance, `administrator@vsphere.local`, and root of one ESX host
- **Passwords:** the one for the backup server, and the **encryption password** of the backup. Without it, the backup is useless. Keep them **outside** vCenter
- **VCF:** if VCF manages this vCenter, follow the VCF guide. SDDC Manager must fit too

## Set Up the Backup

1. Open `https://<vcenter>:5480`, and sign in as root.
2. **Backup → Configure.**
3. Enter the place, for example `sftp://backup.example.com/vcenter`. SFTP, FTPS, HTTPS, NFS and SMB work. **FTP and HTTP aren't secure.**
4. Set the time, once a day.
5. Set an **encryption password**. The backup contains secrets, also the keys of a Native Key Provider.
6. Enter how many to keep.
7. Click **Backup Now** once, and wait for *Complete*.

Also do these:

- **Distributed switches:** export their settings now and after each change. A restore can lose changes made after the backup
- **Key providers:** back up a *Native Key Provider* to a file once
- Write down which ESX host vCenter runs on. Keep the **installer ISO of your exact version**

**vCenter HA isn't a backup.** It copies mistakes and damage to the second node.

Source: [Schedule a file-based backup](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/file-based-backup-and-restore-of-a-vcenter-server-environment/schedule-a-file-based-backup.html).

## Repair or Restore?

| What you see | Do this |
|---|---|
| A disk of the appliance is full | Repair. Look with `df -h`, and find out what filled it |
| Login fails, *Signing certificate is not valid* | Repair. **Expired certificates aren't fixed by a restore**: the old ones come back |
| One service is down | Repair. Look at its log first |
| *No healthy upstream* | Check disk space and certificates first |
| The appliance doesn't start any more, or the database is damaged | Support case, then usually restore |
| Someone deleted many things | Often **don't** restore everything. Ask support |

**Certificates:** Broadcom's tool is **vCert**. It shows which certificates have expired, and replaces them. Take a backup or a snapshot first: [KB 385107](https://knowledge.broadcom.com/external/article/385107). Linked vCenters: turn them **all** off before you take snapshots.

Services, read-only:

```bash
service-control --status --all
df -h
```

## Restore vCenter

!!! danger "The time goes back"
    Everything that changed in vCenter since the backup is lost: cluster members, DRS rules, resource pools, permissions. The VMs and their data aren't touched.

1. **Open a support case.**
2. **vSAN?** First do [these steps](../../vsan/operations/backup-restore.md#restore-vcenter-without-breaking-vsan).
3. **Linked vCenters (Enhanced Linked Mode)?** Another one must be running. Never go back to a snapshot of only one of them.
4. Check DNS for the name, **in both directions**.
5. **Turn off the old vCenter.** Don't delete it. Change its name, for example to `vcenter-old`.
6. Mount the **ISO of the same version and build** as the backup. Start the installer in `vcsa-ui-installer`, and choose **Restore**.
7. **Stage 1:** enter the backup place and passwords, then an ESX host. The host can't be in maintenance or lockdown mode, or in a cluster with fully automated DRS. Use the **same name and IP address** as before.
8. **Stage 2:** check the details, then **Finish**. Don't interrupt it.
9. **It failed?** Turn off and delete the **new**, half-restored VM, then start again.

The network needs care: a new vCenter can't connect to a distributed switch port that only the old vCenter can give out. Have a standard switch or an *ephemeral* port group ready.

Sources: [Stage 1](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/file-based-backup-and-restore-of-a-vcenter-server-environment/file-based-vcenter-server-appliance-restore/file-based-restore-stage-1.html), [Stage 2](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/file-based-backup-and-restore-of-a-vcenter-server-environment/file-based-vcenter-server-appliance-restore/file-based-restore-stage-2.html), [Considerations](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/file-based-backup-and-restore-of-a-vcenter-server-environment/restore-considerations-and-limitations.html).

## After the Restore

- **Missing VMs:** if a VM was moved or made after the backup, it can be missing or *orphaned*. It still runs on its host. Find it there, and register it again. **Don't delete anything that looks orphaned**
- **Distributed switch:** compare it with your export
- **vCenter HA:** it must be set up again
- **Content libraries:** look for missing items

## Verify

- [ ] You can sign in, with the local account and with a normal one
- [ ] All hosts are *Connected*, and the number of VMs is right
- [ ] HA and DRS are on, and their rules are right
- [ ] No certificate expires soon
- [ ] Backup software, NSX, monitoring and VCF connect again
- [ ] vSAN health is good
- [ ] **A new backup works**
- [ ] The old VM is deleted only after some days

Test a restore once or twice a year, in a **closed network**. A second vCenter with the same name must never reach the real hosts.

Nothing here was run on a production system.

## See also

- [vCenter — Procedures](procedures.md)
- [vCenter — Common Issues](../troubleshooting/common-issues.md)
- [vCenter — Health Checks](health-checks.md)
