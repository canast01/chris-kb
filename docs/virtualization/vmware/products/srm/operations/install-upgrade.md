---
tags:
  - operations
  - srm
  - vmware
description: "How to prepare for a Site Recovery Manager (SRM) upgrade, choose the right order, and check both sites."
---
# SRM — Install and Upgrade

<div class="kb-summary">
How to prepare for a Site Recovery Manager (SRM) upgrade, choose the right order, and check both sites.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Check versions and upgrade paths" {shape: rectangle}
s2: "Check that all plans and groups are healthy" {shape: rectangle}
s3: "Back up and export" {shape: rectangle}
s4: "Choose the upgrade order" {shape: rectangle}
s5: "Upgrade one site at a time" {shape: rectangle}
s6: "Check both sites before you go on" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

For a new installation, use the [deploy page](../deploy/index.md). This page covers
upgrades. It uses Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), plus general safety advice. Follow the full guide for
your **exact version** too.

!!! danger "Back up each site's SRM database before you upgrade it"
    Broadcom says that without one, a failed upgrade **loses all SRM data**. A snapshot
    isn't enough. Use the [backup steps](backup-restore.md#back-up-the-database).

!!! danger "Check that every version works together"
    Incompatible SRM and vSphere Replication versions can stop the **vSphere Client**
    working. Check every step of your plan before you start.

## Check That You're Ready

1. Check the supported upgrade paths in the
   [Interoperability Matrix](https://interopmatrix.vmware.com/Upgrade). Also check that
   every version will work together **at each step**. vCenter must be on a **supported
   version** before you upgrade SRM at that site.
2. Make sure vCenter is running at **both sites**.
3. Check that every recovery plan is **Ready**, with no cleanups pending. Every protection
   group and VM must be **OK**, and each group's recovery status must be **Ready**.
4. Export the configuration, and write down any changed advanced settings. Just before you
   upgrade a site, back up its SRM database.
5. Check the [certificates](../security/encryption.md#certificates), storage space, and the
   storage adapter (SRA) vendor's guide.
6. Get approval. Agree when you'll stop, how you'll undo the upgrade, and what happens if
   you need a recovery partway through.

## Choose the Upgrade Order

Broadcom's 9.0 guide gives two options. **If vCenter needs an update to reach a supported
version, work out the order with the guide or Broadcom Support first.**

### Option 1: One Site at a Time

Upgrade the **protected site first**, so you can recover at the other site if the upgrade
goes wrong. If each site protects the other, start with the **most critical site**.

1. Any extra vSphere Replication servers
2. The vSphere Replication appliance. **Restart SRM afterwards**
3. SRM
4. SRAs, if you use array-based replication
5. vCenter
6. ESXi hosts
7. Check that everything works together and is healthy. Then do steps 1–6 at the other site

### Option 2: Recovery Parts First

1. At the protected site, do steps 1–4 from Option 1
2. Check that everything is healthy, then do the same at the recovery site
3. Upgrade vCenter at the protected site, then at the recovery site
4. Check the site pair, protection groups and recovery plans
5. Upgrade the recovery site's ESXi hosts, then the protected site's

The guide says you can upgrade ESXi at any time, but still check that it's compatible. Use
the host upgrade guide, because VMs may need to move. After the hosts are done, use a
separate plan for VM hardware and VMware Tools.

With **Enhanced Linked Mode**, don't upgrade SRM and vSphere Replication under more than
one vCenter at the same time.
The vCenters at the two sites must also be **direct replication partners**, or the upgrade
might fail. Check this first.

## Update the SRM Appliance

These steps are for an update in the appliance management page. Other upgrades may need
different steps, so check the guide first. **Do one site at a time:**

1. Check the backup again, and make sure nothing is running at either site.
2. Open `https://<srm-appliance-fqdn>` and launch the appliance management page. Check the
   certificate, then sign in as `admin`.
3. Select **Update**, then **Edit**. Choose Broadcom's update files from a trusted
   repository or CD-ROM, then select **OK**.
4. Check the version, then select **Install**. Read the license agreement, then select
   **Install** again. The appliance restarts when it's done.
5. Refresh the page, then sign in again. **Select Reconfigure and finish the steps.** Check
   that you're using the **correct vCenter**.
6. Check both sites before you go on.

## If Something Fails

Stop, and save the exact error and the logs from **both sites**. Don't restore a snapshot
or database, unregister anything, or upgrade the other site to see if it helps. Follow the
[escalation steps](../troubleshooting/escalation.md).

---

## See also

- [SRM — Health Checks](../health-checks/)
- [VMware SRM — Common Issues](../../troubleshooting/common-issues/)
- [SRM — Procedures](../procedures/)

## Verify

At **both sites**, check these without starting a recovery:

- All the versions are the ones you planned, and they work together
- The site pair is connected, and SRM opens without errors
- Protection groups and VMs are **OK**, and recovery plans are **Ready**
- Replication, SRAs, mappings and placeholder datastores have no new errors
- Custom steps have been reviewed, because a test can run them. If a test is approved,
  use the [safe test steps](procedures.md#safe-recovery-test)
