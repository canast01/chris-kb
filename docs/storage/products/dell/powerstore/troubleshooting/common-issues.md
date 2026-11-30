---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "What to check first when PowerStore hosts, replication, Metro, storage space or sign-in has a problem."
---
# PowerStore — Common Issues

<div class="kb-summary">
What to check first when PowerStore hosts, replication, Metro, storage space or sign-in has a problem.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Find what is affected" {shape: rectangle}
s2: "Check both nodes and every array involved" {shape: rectangle}
s3: "Save the exact error" {shape: rectangle}
s4: "Get help before a risky change" {shape: rectangle}
s5: "Check the result safely" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

Command names, actions and limits come from Dell's **PowerStore CLI guides for 5.x** on the
[Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos), unless another source is linked. The rest is general safety advice.
Check the guides for your version. Nothing here was run on a real array.

!!! danger "Don't make the outage worse"
    Restarting a node, deleting data, resuming replication or promoting Metro can cause
    **more damage**. If apps are down, tell the incident lead and contact Dell Support.

1. Check which apps, hosts, volumes and arrays are affected.
2. Save the exact alert, error, time and recent changes.
3. Run the [health checks](../operations/health-checks.md). **A failed or empty check
   doesn't mean healthy.**
4. Check the [known issues](known-issues.md), then make one approved change at a time.

## A Host Can't See a Volume

1. Check the **exact array, volume ID, WWN and host**.
2. Check whether it's meant to be attached to a host or a host group. **Don't give another
   host access just to test it**, because two hosts could damage the data.
3. Check the host's initiators, and its zoning or network, on **every path**.
4. Check both nodes, the ports and the host's multipath settings. Use the guides for your
   operating system and PowerStore version.
5. If some paths still work, **protect them**. Don't restart multipath, sign out of iSCSI or
   remove disks until you know what that could affect.
6. Scan for the disk using the operating system's guide. Match its WWN and size. **Never
   format it to fix access.** Follow the [disk
   checks](../operations/procedures.md#check-the-disk-on-the-host).

## Replication Isn't Healthy

1. Check the session type, state, roles and latest copy on **both arrays**.
2. Check **which copy has the right data** and which way it will copy.
3. Check networks, certificates, clocks, versions, space and sign-in on both sides.
4. Don't resume, sync, fail over or reprotect until the owner agrees on the right copy and
   direction. **The wrong choice could overwrite it.**
5. Use the steps for [planned failover](../operations/procedures.md#planned-asynchronous-failover),
   [unplanned failover](../operations/procedures.md#unplanned-asynchronous-failover) or
   [reprotect](../operations/procedures.md#reprotect-after-failover).

## Metro Has a Problem

!!! danger "Don't promote a site until the other site is blocked"
    If both sites can write, their data can split and changes can be lost. **Losing
    contact with a site or the witness doesn't prove that site has stopped.**

1. Tell the incident lead and contact Dell Support.
2. Check the session, the **witness**, and which hosts can write at **both sites**. The CLI
   guide calls it a witness, so don't use mediator steps or ports from old pages.
3. **If neither site can reach the witness, don't promote a site by hand.** Get help from
   Dell Support.
4. Don't promote a site because a set time has passed. Follow **every** [Metro
   step](../operations/procedures.md#metro-failures).

## Storage Is Slow

1. Check when it started, which apps are affected, and what changed.
2. Compare the array, host, network and app over the **same period**. Use the normal level
   for your systems.
3. Check failed paths, node alerts, space, performance limits, migrations and replication.
4. Don't change a performance policy, move a volume or turn off a feature without checking
   what else it affects. Save the old settings and get approval.

## Storage Is Nearly Full

!!! danger "Don't delete snapshots or clones just to make space"
    Deleting **one snapshot is permanent**, and deleting a volume also deletes its
    snapshots. Someone may need them for recovery, backups or a legal hold.

1. Contact Dell Support early. Check what's using the space, and how fast it's growing.
2. With the owners, **stop or reduce new data safely**. Don't stop a backup or replication
   without checking the risk.
3. Plan more space, or an approved move to a place with enough room. Moving data can also
   use space and affect performance.
4. If something may need to be deleted, follow **every** [delete
   check](../operations/procedures.md#delete-a-volume-or-snapshot). Deleting it might not
   free the space you expect. Don't empty the Recycle Bin without the owner's approval.

## A Snapshot Failed

Save the error, then check the space, protection policy and any limits for your version.
Find the latest **good** snapshot and separate backup. Don't delete older copies to make
room. After an approved fix, check that a new snapshot works. **That doesn't prove the app
can be restored.**

## You Can't Open PowerStore Manager

1. Check whether **hosts can still reach their storage**. Don't assume they can or can't.
2. Check the address, DNS, network and certificate. Don't skip a certificate warning.
3. Find out whether maintenance is running. **Don't restart a node to get the page back.**
4. If it isn't planned or hosts are affected, contact Dell Support.

## An Account Is Locked or Sign-in Fails

1. **Find out why before you unlock it.** It could be an attack. Contact your security team
   if anything looks wrong.
2. Check the account's owner, recent sign-in attempts, and any jobs with an old password.
3. Use the approved steps for your version. Don't share an account, turn off certificate
   checks or put a password in a command.

---

## See also

- [Powerstore — Diagnostics](../diagnostics/)
- [Powerstore — Escalation](../escalation/)
- [Powerstore — Health Checks](../../operations/health-checks/)

## Verify resolution

- The apps and data are correct, and the **app owners agree**
- **Every host** has the paths it should to both nodes, and they all work
- Replication and Metro are healthy on **every array involved**
- There are no new alerts, and no check failed or left anything out
- Separate backups still work, and the changes have been recorded

**Don't mount or write to a volume just to prove that a fix worked.** It could be in use, or
be the wrong copy. If a test is needed, use an approved test volume.
