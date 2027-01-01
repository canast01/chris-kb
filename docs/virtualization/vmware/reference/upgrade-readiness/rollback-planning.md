---
tags:
  - upgrade
  - vmware
  - reference
description: "What can be undone after a VMware upgrade: vCenter, ESX, NSX, vSAN, VxRail, VMware Tools and hardware versions, with the steps that make it final."
---
# VMware — Going Back After an Upgrade

<div class="kb-summary">
What can be undone, what can't, and which step makes it final.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Software upgraded"
b: "Tested for\nsome days?" {shape: diamond}
c: "Go back is\nstill possible"
d: "Now the final steps:\ndisk format, switch,\nVM hardware"
a -> b
b -> c: "no"
b -> d: "yes"
```

**Do the software first, and the "final" steps some days later.** Most upgrades can be undone until you do one of those.

## What can be undone?

| Part | Way back | Good to know |
|---|---|---|
| vCenter, **major** upgrade | New one off, old one on | The old appliance must still exist |
| vCenter, **update** | Snapshot taken while it was **off**, or a restore from the file backup | See *vCenter* below |
| ESX host | The version before, at start-up | **Only one version back**, and easy to lose. See *ESX* below |
| NSX | A restore from its own backup | No VM snapshots. See [NSX](nsx-upgrade.md#going-back) |
| VxRail | Dell support | Don't roll back single parts yourself |
| VMware Tools | Uninstall, then install the older one | Installing an older one over it [isn't supported](https://knowledge.broadcom.com/external/article/316373/downgrade-of-vmware-tools-is-not-support.html) |

## Steps that are final

| Step | Why |
|---|---|
| **vSAN disk format** | After it, you [can't roll back the hosts](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/upgrading-the-vsan-cluster/about-the-virtual-san-disk-format.html) |
| **Distributed switch version** | It [can't go back](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-networking/basic-networking-with-vnetwork-distributed-switches/upgrade-a-vsphere-distributed-switch-to-a-later-version.html), and older hosts can't join. Export its settings first |
| **VM hardware version** | There's no downgrade button. You need [a snapshot from before, Converter, or a new VM with the old disk](https://knowledge.broadcom.com/external/article/339998/downgrading-the-virtual-machine-hardware.html) |

None of them has to happen on the day of the upgrade.

## vCenter

- **Linked vCenters:** shut **all** of them down, take a snapshot of each while they're off, then start them. To go back, [revert all of them](https://knowledge.broadcom.com/external/article/313886). Reverting only one breaks the link between them
- Take these snapshots in the **host's** own web page, because vCenter is off
- After a restore from a backup, some settings are [as old as the backup](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/file-based-backup-and-restore-of-a-vcenter-server-environment/restore-considerations-and-limitations.html): resource pools, cluster members, DRS rules. VMs made later must be added again

## ESX

1. Put the host in maintenance mode, and restart it.
2. While the first bar loads, press **Shift+R**.
3. Check the build number that it shows, and press **Y**.

This is permanent: you can't switch forward again. ([KB 316592](https://knowledge.broadcom.com/external/article/316592/how-to-rollback-an-esxi-host-to-a-previous.html))

!!! warning "How the old version gets lost"
    **Every** installed or removed package replaces the stored old version. vSphere HA does this too: from 7 to 8, a host installs a new HA package **as soon as it leaves maintenance mode**. To keep the way back, Broadcom says to [switch HA off before the upgrade](https://knowledge.broadcom.com/external/article/386377/cannot-revert-esxi-version-when-upgradin.html). Without HA, **no VM restarts by itself if a host fails**. So keep that time short.

If the old version is gone, install it new and restore the host's settings. So save them before:

```bash
vim-cmd hostsvc/firmware/sync_config
vim-cmd hostsvc/firmware/backup_config     # shows a download link
```

## Before you begin

- [ ] A backup from today for vCenter and NSX, stored **outside** the platform
- [ ] The installers of the **old** versions. A backup [only fits its own version](https://knowledge.broadcom.com/external/article/425740/message-the-restore-process-requires-tha.html)
- [ ] Passwords and passphrases of the backups, where everybody can find them
- [ ] Room for a second vCenter, or a snapshot taken while it's off
- [ ] Settings of the hosts and distributed switches saved
- [ ] The way back was **tried once**, in a test environment
- [ ] The time it takes is in the plan, with the latest hour to decide

## Go on or go back?

Agree on this **before** the work starts. An example:

| What you see | Do |
|---|---|
| All fine, or small problems with a known fix | Go on |
| One host has problems | Leave it in maintenance mode, and stop there |
| vSAN, NSX or VM moves don't work | Stop. Call support **before** you change more |
| Important VMs are down | Restore the service first. Go back if that's the quickest way |
| The agreed hour is reached | Decide. Don't try "one more thing" |

Snapshots: delete them one by one when you're sure, as in [Snapshot Impact](../../topics/snapshot-impact/index.md).

Nothing here was run on a production system.

## See also

- [Before You Start](pre-upgrade-checklist.md)
- [After the Upgrade](post-upgrade-validation.md)
- [vCenter Upgrade Readiness](vcenter-upgrade.md)
