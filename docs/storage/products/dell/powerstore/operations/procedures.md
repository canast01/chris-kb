---
tags:
  - dell
  - operations
description: "How to set up PowerStore storage, protect it, test recovery and make high-risk changes safely."
---
# PowerStore — Procedures

<div class="kb-summary">
How to set up PowerStore storage, protect it, test recovery and make high-risk changes safely.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check the array, version and resource" {shape: rectangle}
s2: "Check which hosts and apps use it" {shape: rectangle}
s3: "Check backups and replication" {shape: rectangle}
s4: "Get approval" {shape: rectangle}
s5: "Make one change" {shape: rectangle}
s6: "Check PowerStore, hosts and apps" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

The commands come from Dell's **PowerStore CLI Reference Guide 5.x (Rev. A14)** and **CLI
User Guide 5.x (Rev. A11)**. Get the guides for your version from [Dell's PowerStore Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is
general safety advice. Nothing here was run on a real system.

!!! danger "Check these before any change"
    - **Name the array every time with `-d`.** Without it, the command goes to the saved
      default array, or to your own computer if there isn't one.
    - **Use the exact `-id`.** Check its name, size, hosts and replication first.
    - Make sure you have a backup **on another system** that you know can be restored.
      Snapshots on the same array don't replace it.

Commands use this format:

```text
pstcli <switches> <object> [<qualifier>] <action> [<options>]
```

Save the array's trusted certificate first, then use `-ssl reject`. **Don't use `accept` or
`store`** in scripts, because they trust unknown certificates automatically. Don't put
passwords or tokens in commands, scripts or tickets. In the examples below, replace
`<switches>` with your approved connection options, **including `-d <array>`**.

By default, `show` lists only **100 items**. `-all` shows up to **2,000**. For longer lists,
use `-offset` and `-limit`. **Don't treat a partial list as complete.**

---

## Create and Attach a Volume

1. Check the space, hosts, owner, protection policy and performance needs.
2. For a cluster, check whether the volume should go to the **host group**. Only let hosts
   share a volume if their file system or cluster software supports it.
3. Create the volume, record its ID, and check it before you attach it:

```text
pstcli <switches> volume create -name <name> -size <size>
pstcli <switches> volume -id <volume-id> show
pstcli <switches> volume -id <volume-id> attach -host_id <host-id>
```

For a host group, use `-host_group_id` instead of `-host_id`. Size letters (`M`, `G` and
`T`) are case-sensitive. Assign the right protection policy **before** production use.

## Check the Disk on the Host

!!! danger "Formatting the wrong disk can destroy live data"
    Match the volume's **WWN and size** with the disk on the host. Then check its mounts,
    LVM, multipath, file systems and owner. **If there's any data, a warning, or you're
    not sure, stop. Never force a format.**

Use the operating system's guide to scan for the disk and set up multipath. Have a second
person confirm it's the right disk before anyone formats it. Check it again after a
restart.

---

## Create NAS Storage

1. Check the network, DNS, sign-in, backups and who needs access.
2. Create the NAS server, file system and shares using PowerStore Manager or the CLI guide
   for your version. In the 5.x CLI, a file system must be **at least 3 GB**.
3. Only allow the NFS hosts that need access. **Don't give a whole network write access**
   just to make it work. Choose the security type with your security team.
4. For SMB, check the sign-in, share access and file permissions separately.
5. Test access from an approved system, and check that blocked systems **can't** connect.

---

## Create a Snapshot

```text
pstcli <switches> volume -id <volume-id> snapshot -name <name>
pstcli <switches> file_system -id <file-system-id> snapshot -name <name>
```

Check the snapshot, its time and when it expires. For an app that uses several volumes, use
a **volume group that keeps writes in order**, and follow the app's backup guide. A
snapshot doesn't prove that the app will recover.

---

## Restore or Refresh a Volume

!!! danger "This replaces the data on the volume"
    Newer changes can be lost. By default, PowerStore makes a backup snapshot first.
    **Don't turn this off.** It doesn't replace a separate backup. On a Metro volume,
    restore is **disruptive** unless Metro is **Paused**.

This page has **no restore or refresh command to copy**. Check these, then use the guide
for your version:

1. Decide whether you can restore only the missing data, or test a clone first. Don't
   attach the clone to production hosts.
2. Check the source, target and time. Make sure the change is going the **right way**. A
   restore only works from one of the volume's **own immediate snapshots**.
3. Check any replication or Metro setup. Make sure there's a backup on another system that
   you know can be restored.
4. Stop the app and every host from using the volume. Check that they've stopped, and get
   final approval.
5. Make sure the **backup snapshot is turned on**. Afterwards, check that it exists, then
   check the data before users return. Keep it until the owner agrees it isn't needed.

---

## Clone a Volume

1. Check that there's enough space, and that the data can be used for this purpose.
   **Production data may be confidential.**
2. Don't attach the clone to the original host until you've checked the operating system's
   advice. Duplicate disk IDs can make hosts use the **wrong disk**.
3. Create it without attaching it, then check its ID:

```text
pstcli <switches> volume -id <source-volume-id> clone -name <clone-name>
```

4. Check its protection policy. Don't assume it's protected, and don't let its apps contact
   production.

---

## Add or Remove a Host

**To add a host:** check its operating system, every initiator and its zoning or network.
Check that its initiators aren't used by another host. Then use the guide for your version,
and check every path before production use.

**To remove one:**

1. Check the host ID, initiators, volumes, host group and owner. **Other hosts may share the
   same volumes.**
2. Stop its apps, then unmount and remove the disks using the operating system's guide.
   Check that nothing still uses them.
3. Record its access, and get approval. Remove it **only from the volumes it should lose**.
   Check the shared volumes on the other hosts after each step.
4. **Don't delete the volumes** to remove a host.

---

## Delete a Volume or Snapshot

!!! danger "Some deletions can't be undone"
    - Deleting a volume **also deletes its snapshots**.
    - `-immediate` **skips the Recycle Bin**, so the volume is gone for good.
    - Deleting **one snapshot** is **immediate and permanent**.

This page has **no delete command to copy**. First, check the WWN, owner, hosts, backups,
snapshots, clones and replication. Have a second person check the ID, and get approval. A
volume can't be deleted while it's attached, in a volume group, or has a protection policy.
**Don't remove those protections just to make the deletion work.** For Metro, follow the
guide's full removal steps first.

---

## Set Up Replication

1. Check that both versions work together, and check the network, space, time and access at
   **both arrays**.
2. Agree how much data each app can afford to lose (RPO). In the 5.x CLI, the choices are
   `Five_Minutes`, `Fifteen_Minutes`, `Thirty_Minutes`, `One_Hour`, `Six_Hours`,
   `Twelve_Hours`, `One_Day` and `Zero`. They **don't all work with every replication
   type**, and they aren't a guarantee.
3. Set up the remote system, replication rule and protection policy using the guide for
   your version.
4. Assign the policy to the **right volume, volume group or NAS server**. Check that the
   source and destination are the right way round.
5. Wait for the first sync. Check its age, errors and alerts on **both arrays**.
6. Plan and run an approved [failover test](#test-asynchronous-failover).

---

## Test Asynchronous Failover

!!! danger "Don't use a real failover for a drill"
    Use a **failover test**. While it's running, **you can't start a planned or unplanned
    failover**. Agree what you'll do if there's a real outage.

1. Check the session is **asynchronous** and that you're on the **destination** array.
   Check that the guide allows a test in its current state.
2. Make sure the test hosts **can't reach production**, users or outside services.
3. Get approval. Choose the last synced data or the right snapshot. While the test runs,
   don't change which volumes are in the destination volume group.
4. Follow the guide for `start_failover_test`, then check the apps and data.
5. To keep anything from the test, plan how before you stop it. Shut down the test apps and
   hosts.
6. Follow the guide for `stop_failover_test` on the **destination**. This returns the
   storage to its normal state and role. Check that replication is healthy.

**If there's a real outage during a test:** stop and get expert help. For an unplanned
failover, `-use_test_copy` **keeps the test data**, so it could bring the wrong data online.

---

## Planned Asynchronous Failover

1. Get approval from the app, storage and network teams. Check that both arrays and
   replication are healthy.
2. **Stop all apps and hosts from using the source storage**, and check that they've
   stopped.
3. Use the guide for your version. Start from the **source**, and make sure the failover is
   set as **planned**. Decide beforehand whether to use automatic reprotect.
4. If the sync fails, the session can go to `System_Paused`. **Stop, and don't force it.**
   Check both arrays and contact Dell Support.
5. Check that the destination data is right, and that hosts **can't write to the source**.
   Then start the apps in the agreed order.
6. Before you [reprotect](#reprotect-after-failover), check which copy has the right data.

---

## Unplanned Asynchronous Failover

!!! danger "You could lose recent changes"
    An unplanned failover uses the **last shared sync point**, unless you choose a
    snapshot. If the source is still running, **both sites could have different data**.

1. Check the outage with the incident lead. **Losing contact with the source doesn't prove
   it has stopped.**
2. Block every host from writing to the source in a way you can check.
3. Check the age of the destination data, and get the owner's approval for any data loss.
4. If a failover test is running, stop and get expert help before you continue.
5. With Dell Support, follow the guide from the **destination**. Don't use `-force` just to
   clear an error.
6. Check the data before users return. Keep the source blocked when it comes back online.

---

## Reprotect After Failover

!!! danger "Choosing the wrong direction can overwrite the right data"
    For asynchronous NAS server replication (4.0 and later),
    `-discard_changes_after_failover` **throws away everything written since the
    failover**. Only use it if the owner agrees that all of it can be lost.

1. Find out which copy has the right data, and make sure the other one can't be written to.
2. Make sure there's a backup on another system that you know can be restored.
3. Check you're on the array reported as the **source**, and that the session has failed
   over.
4. Check the direction with a second person, and get approval. Follow the guide for your
   version.
5. Wait for the sync to finish, then check the data and alerts on **both arrays**.

---

## Metro Failures

!!! danger "Don't promote a site until the other site is blocked"
    Promote gives hosts access **even if that site isn't the preferred one**. If both sites
    can write, their data can split and changes can be lost. **Losing contact with a site
    doesn't prove it has stopped.**

1. Tell the incident lead and contact Dell Support. Check the session and which hosts can
   write at **both sites**.
2. **Block writes at the other site, and check that they're blocked.**
3. Check which copy has the right data. Get approval from the app and storage owners.
4. Promote and demote only work when the session is **Fractured** or **Paused**. Don't
   pause or break Metro just to make a command work. Follow the guide for your version with
   Dell Support.
5. Before a promote, PowerStore makes a local snapshot that **expires after 3 days**. Make
   sure you also have a backup elsewhere that can be restored.
6. **Before the sites reconnect**, agree with Dell Support which copy to keep and how to
   reconnect them. The 5.x CLI has **no** `resync` action. Don't guess at another one.

---

## Move a Volume Between Appliances

In the 5.x CLI, use `migration_session` to move a volume to another appliance. **This isn't
a storage tier change.** Check the space, host paths, multipath, replication and limits for
your version. Plan the cutover, and don't turn on automatic cutover unless the owners agree.
Check every host before and after. To import from another array, use Dell's import guide.

---

## NAS Maintenance and Performance Limits

- **NAS servers:** moving one can interrupt users. Check the users, node health and steps
  for your version first. Don't use the old failover commands.
- **Performance limits:** a low limit can slow down or stop an app. Record the current
  settings, get approval, then watch the app after the change. Check the policy type and
  command for your version.

---

## Verify

- You checked the **right array, version and resource ID**, and no list was cut short
- Only the right hosts have access, and **every path** works
- App owners have checked their apps and data
- Snapshots, replication and alerts are healthy on **every array involved**
- Backups on another system still work, and the change has been recorded

---

## See also

- [Powerstore — Health Checks](../health-checks/)
- [Powerstore — CLI Reference](../cli-reference/)
- [Powerstore — Common Issues](../../troubleshooting/common-issues/)
