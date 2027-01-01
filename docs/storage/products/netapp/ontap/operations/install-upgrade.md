---
tags:
  - netapp
  - ontap
  - operations
description: "Plan and run an ONTAP upgrade: allowed steps between versions, checks before, the automated upgrade, and what to do afterwards."
---
# ONTAP — Upgrade

<div class="kb-summary">
Plan the steps, check first, let ONTAP do the upgrade, and tidy up afterwards.

*Applies to: ONTAP 9.14.1 to 9.20.1*
</div>

For a new system, see [Deploy](../deploy/index.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
p: "Plan the path\nand read the notes"
c: "Check the cluster\nand the servers"
v: "cluster image validate"
u: "cluster image update\none partner after the other"
a: "Check, addresses home,\ndisk package"
p -> c -> v -> u -> a
```

## Before you begin

- **Access:** `admin` on the cluster, and an account on the NetApp Support Site for the download
- **Time:** ONTAP can work out how long it takes (step 5)
- **Single node?** Then the upgrade **interrupts** the service

## Which Steps Are Allowed

| From | To 9.20.1 | To 9.19.1 | To 9.18.1 |
|---|---|---|---|
| 9.19.1 | Direct | | |
| 9.18.1 | Direct | Direct | |
| 9.17.1 | Direct | Direct | Direct |
| 9.16.1 | Direct | Direct | Direct |
| 9.15.1 | First 9.19.1 | Direct | Direct |
| 9.14.1 | First 9.18.1 | First 9.18.1 | Direct |

For older versions, see NetApp's [upgrade paths](https://docs.netapp.com/us-en/ontap/upgrade/concept_upgrade_paths.html). First install the newest **patch** of the version that you have.

**How long is a version supported?** Counted from its release:

| Years | You get |
|---|---|
| 1 to 3 | Everything, with new patches |
| 4 and 5 | Help from support, but **no new patches** |
| 6 to 8 | Only the documentation |

For example, 9.14.1 came out in January 2024, so its patches end around January 2027. NetApp's Support Site has the exact date. [Release dates](https://docs.netapp.com/us-en/ontap/release-notes/release-support-reference.html)

## Prepare

1. **Get a report:** *Upgrade Advisor* in Digital Advisor, or the *Upgrade Health Checker* if the cluster can't reach the internet. They find most problems early
2. **Read the release notes** of every version on the way
3. **Check the servers:** multipath, ESX, SnapCenter and backup software must support the new version. Ask the [NetApp matrix](https://imt.netapp.com/)
4. **Check SnapMirror:** both sides must be [allowed to work together](https://docs.netapp.com/us-en/ontap/data-protection/compatible-ontap-versions-snapmirror-concept.html) during the upgrade
5. **Run the [Health Checks](health-checks.md).** Takeover must be possible for each node, and no disk may be broken
6. **Restart the management controller** (SP or BMC) of each node, as NetApp advises. This doesn't affect data
7. **Tell the server teams.** At each switch between partners, there's a short pause

## Upgrade

NetApp recommends the automated way, best in **System Manager**: *Cluster → Overview → ONTAP Update*. On the command line:

```bash
cluster image package get -url https://web.example.com/ontap/image.tgz
cluster image package show-repository
cluster image validate -version 9.20.1
cluster image show-update-progress
cluster image update -version 9.20.1 -estimate-only
cluster image update -version 9.20.1
cluster image show-update-progress
```

- **Fix all errors** that `validate` shows, and best all warnings too. Then validate again
- **Don't move data or change anything** while it runs
- **It stops by itself** if something fails. Read the message, fix the cause, and then `cluster image resume-update`
- After each switch, ONTAP waits 8 minutes for the servers. Set another time with `-stabilize-minutes`
- With 8 or more nodes, it upgrades in two groups

**Don't take over nodes by hand** for this. The automated upgrade does it in the right order.

## Afterwards

```bash
version
cluster image show
network interface show -is-home false
network interface revert -vserver * -lif *
```

1. Every node shows the new version
2. All addresses are on their home ports
3. **Update the disk package** (DQP). It's [not part of the upgrade](https://docs.netapp.com/us-en/ontap/upgrade/task_what_to_do_after_upgrade.html)
4. Check the paths **on the servers**, and one backup

**Going back** isn't a normal step. It's called *revert*, has many conditions, and needs NetApp's guide. So test on a smaller cluster first.

## Verify

- The [Health Checks](health-checks.md) show the same as before
- `storage failover show`: takeover is possible for each node
- SnapMirror has run since the upgrade

## See also

- [Release Notes](../release-notes.md)
- [SnapMirror Upgrade](../../snapmirror/operations/install-upgrade.md)
- [Common Issues](../troubleshooting/common-issues.md)
