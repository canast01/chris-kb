---
tags:
  - operations
  - vmware
  - vcenter
description: "Update or upgrade vCenter: what to check, the right order, the steps and how to go back."
---
# vCenter — Install & Upgrade

<div class="kb-summary">
Update or upgrade vCenter safely: what to check first, the steps, and the way back.

*Applies to: vCenter 9.x (VCF/VVF 9) and vCenter 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

c: "Check versions"
b: "Backup and test it"
v: "vCenter first"
h: "Then the hosts"
t: "Then Tools and\nhardware version"
c -> b -> v -> h -> t
```

## Before you begin

- **Access:** *Administrator* in vCenter, root on the appliance
- **Time:** 1 to 3 hours for an upgrade. Virtual machines keep running, but you can't manage them, and backups can't run
- **Backup:** a file-based backup of today, on another system. Do you know the password for it?
- **Certificates:** none ends in the next weeks. See [Certificates](../security/encryption.md)
- **DNS and time:** forward and reverse lookup of the vCenter name work, and the clock is right
- **Plugins:** are backup, storage and NSX ready for the new version?

## Update or Upgrade?

| | Update | Upgrade |
|---|---|---|
| Example | 8.0 U3 to a newer 8.0 U3 patch | 8.0 to 9.x |
| What happens | The same appliance gets new packages | You get a **new** appliance. Settings are copied |
| Way back | Snapshot or backup | The old appliance |

In VCF, use SDDC Manager or VCF Operations for both. Don't do it by hand.

## Check the Versions

1. [Interoperability matrix](https://interopmatrix.broadcom.com): do vCenter, the hosts, NSX and the other products fit together? Is the upgrade path allowed?
2. [Release notes](../release-notes.md): known issues, and removed features.
3. **Is the target newer?** A higher number isn't always newer. Compare the release dates: a late patch of 8.0 can be newer than an early 9.0. Going "back in time" isn't supported.

Before **9.0**, change these, because they're gone:

| Removed in 9.0 | Use |
|---|---|
| Baselines in Lifecycle Manager | Images, for every cluster |
| Integrated Windows Authentication | Active Directory over LDAPS, or a login service such as Entra ID |
| vSphere Trust Authority | Another key provider |

## Update

1. Take the file-based backup, then a snapshot of the vCenter machine.
2. Open `https://<vcenter>:5480`, then *Update*.
3. Choose the version, and run the check before the update.
4. Install it. The appliance may restart.
5. Do the [checks](#verify). Delete the snapshot within 3 days.

## Upgrade

1. Take the file-based backup.
2. Start the installer from the ISO, and choose *Upgrade*.
3. **Stage 1** makes the new appliance. It needs a temporary IP address.
4. **Stage 2** copies the data. Then the old appliance switches off, and the new one takes over its name and address.
5. Do the [checks](#verify).
6. Keep the old appliance, **switched off, with its network card disconnected**, for 3 to 7 days. Then delete it.

From 8.0, *Reduced Downtime Upgrade* does the same with only some minutes of interruption. You find it under *vCenter → Updates*.

!!! danger "Never let both run at the same time"
    They have the same name and address. After a reduced downtime upgrade, the old appliance can even delete the new one when it starts ([KB 313288](https://knowledge.broadcom.com/external/article/313288)).

## Go Back

| After | Do this |
|---|---|
| An update | Go back to the snapshot, or restore the backup |
| An upgrade | 1. Switch off the new appliance. 2. Switch on the old one. 3. Wait for the services, and check the hosts. See [Broadcom's steps](https://knowledge.broadcom.com/external/article/320223) |
| A reduced downtime upgrade | Follow [KB 311902](https://knowledge.broadcom.com/external/article/311902). Just switching on the old one isn't enough |

Everything that you changed in vCenter since then is lost. New virtual machines still run on the hosts, but you have to register them again.

**Hosts already upgraded?** Then don't go back. An older vCenter can't manage newer hosts.

## Then the Hosts

Update them with an image in Lifecycle Manager, one cluster at a time. See [ESXi — Install & Upgrade](../../esxi/operations/install-upgrade.md).

Last come VMware Tools and the virtual hardware version. You can't lower the hardware version again, so wait until you're sure.

## How Often?

- Follow [Broadcom's security advisories](https://support.broadcom.com/web/ecx/security-advisory)
- A fault that attackers already use: within days
- Everything else: once every three months is a good rhythm

## Verify

- [ ] The version is right: `https://<vcenter>:5480`, page *Summary*
- [ ] All services run: `service-control --status --all`
- [ ] Logins work, for a domain user and for `administrator@vsphere.local`
- [ ] All hosts are connected, and there are no new alarms
- [ ] A test vMotion works
- [ ] Backup, NSX and monitoring can log in
- [ ] A new file-based backup runs through

## See also

- [vCenter — Backup & Restore](backup-restore.md)
- [vCenter — Common Issues](../troubleshooting/common-issues.md)
- [vCenter — Health Checks](health-checks.md)
