---
tags:
  - operations
  - san
description: "Check the upgrade path for Brocade SANnav 3.0.1x, prepare the server, and upgrade the prerequisites before SANnav itself."
---
# Brocade SANnav — Install and Upgrade

<div class="kb-summary">
Check your upgrade path, prepare the server, and upgrade SANnav in the right order.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
p: "Check the upgrade path"
b: "Back up and copy it away"
o: "Stop SANnav and upgrade the OS"
r: "Upgrade the prerequisites as root"
s: "Start SANnav"
u: "Upgrade SANnav as sannavmgr"
v: "Check every fabric"
p -> b
b -> o
o -> r
r -> s
s -> u
u -> v
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** root or `sudo` for the first part, and `sannavmgr` for the second
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** you lose SANnav's alerts during the upgrade, so tell the monitoring team

For a new server, use the [deployment page](../deploy/index.md).

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## Check the Upgrade Path

| You have | You can go to |
|---|---|
| 3.0.1a | 3.0.1b |
| 3.0.1 | 3.0.1a or 3.0.1b |
| 3.0.0a | 3.0.1a or 3.0.1b, **not 3.0.1** |
| 3.0.0 or 3.0.0.1 | 3.0.1 or 3.0.1a |
| 2.4.0, 2.4.0a or earlier | **Not straight to 3.0.1x.** Go to 3.0.0 first |
| 2.4.0b, and later 2.4.0x patches | Neither 3.0.0 nor 3.0.1. Ask support |

This is from [Broadcom's table](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/smp-vm-baremetal-deployment/v25222592/migration-paths.html) and the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes). Check it again **before you install any patch**, because a patch can close off an upgrade path.

- You can't upgrade a server you built yourself into the OVA appliance. Back it up, restore to an OVA of the **same version**, then upgrade that
- You can't go from IPv4 and IPv6 back to IPv4 only

## Prepare

1. Check that every switch runs a [version that SANnav supports](../troubleshooting/known-issues.md#limits-to-know)
2. Check that the **seed switch** of each fabric is still supported. If it isn't, change it first. Otherwise, the fabric **stops being monitored for good**, and you have to add it again
3. Check that the license is valid
4. Make a [backup with the optional data](backup-restore.md#back-up-now), and copy it to another server
5. Then collect a **full** set of [support files](../troubleshooting/escalation.md#collect-the-support-files)
6. Check that `/var/tmp` has at least **5 GB** free
7. Plan how you'd rebuild the old version. **A backup can't be restored to a newer one**

## Upgrade

**The order matters.** SANnav must be stopped for the first part, and running for the second:

1. As `sannavmgr`, stop SANnav from the menu (choice **4**)
2. Upgrade the operating system if the new version needs it. On the OVA, use **Broadcom's OS update package**
3. Download the new files, and check their signature. See [Get the Files](../deploy/index.md#get-the-files)
4. As root, open the menu in the **new** prerequisites folder. Choose **1** to check the requirements, then **2** to install:

```bash
cd <prerequisites_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

5. As `sannavmgr`, start SANnav again (choice **3**), and check that it's running
6. In the **new** installation folder, open the menu and choose **1) Install SANnav**. It finds the old version and asks if you want to upgrade
7. Read each question before you answer. **Don't restart anything while it's working**
8. Clear your browser's cache, then log in

If it fails, stop. Don't run it again. Keep the logs, and see [Escalation](../troubleshooting/escalation.md).

The upgrade keeps your settings, history and imported firmware files. It keeps the last **one million** events. If you use a self-signed certificate, SANnav makes a new one.

## Update Only the Operating System

- **OVA:** use Broadcom's OS update package for your version. Don't run a general `yum` update
- **Your own Red Hat server:** first check that SANnav supports the version you'd get. Stop SANnav, update, then start it again

Test on another server first if you can. Check the firewall afterwards.

## Verify

- **About SANnav** shows the new version
- Every service is running
- Every fabric is monitored, and charts have new data. Switches that stream data can take 10 minutes
- A test email arrives

## See also

- [Brocade SANnav — Deployment](../deploy/index.md)
- [Brocade SANnav — Release Notes](../release-notes.md)
- [Brocade SANnav — Backup and Restore](backup-restore.md)
