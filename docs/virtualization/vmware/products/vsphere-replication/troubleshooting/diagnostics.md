---
tags:
  - troubleshooting
  - vmware
  - vsphere-replication
search:
  boost: 1.5
description: "How to collect replication information without changing VMs, appliances or ESXi hosts."
---
# vSphere Replication — Diagnostics

<div class="kb-summary">
How to collect replication information without changing VMs, appliances or ESXi hosts.

*Applies to: vSphere Replication 9.0.x*
</div>
![vSphere Replication — Diagnostics](../../../../../assets/virtualization-vmware-vsphere-replication-troubleshooting-di.svg)

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## Step 1 — Record What's Affected

Record the VM names and IDs, both sites, versions, replication mode, error, start time and
latest replica. Check whether one VM, one server or the whole site is affected. **Don't
pause, recover, remove or reconfigure anything yet.**

## Step 2 — Check Site Recovery

At **both sites**, check the site connection, replication servers, Incoming and Outgoing
replications, Issues, events and alerts. Compare them with the list of VMs that should be
protected. An empty or missing result is **UNKNOWN**.

## Step 3 — Check the Data Path

Find out whether the replication is legacy or Enhanced, then check the correct source,
target and ports in both directions. Use the [port guide](../architecture/ports.md).
A successful TCP test doesn't prove that replication or the return path works. Keep
certificate checks on.

## Step 4 — Check Storage and Data Changes

Check the source VM's disks and target datastore. Check datastore access, free space,
saved recovery points, recent backups and the amount of changed data. **Don't browse or
delete replica files as a health check.**

## Step 5 — Check the Appliance

Use the supported management page to check its version, services, storage, time and
certificate. Service and log names vary by version. Don't copy restart commands from another
version or change the appliance's operating system.

## Step 6 — Check ESXi Logs Safely

Use the log collection steps for your ESXi version and Broadcom Support's instructions. Don't
restart `hbrsvc` or run the old `esxcli hbr` examples. **We didn't confirm that those
commands are documented or safe.** Packet captures can contain private data, so get approval
and use a short time limit.

## Step 7 — Collect a Support Bundle

1. Open the appliance management page: `https://<appliance>:5480`.
2. Select **Summary → Download Support Bundle**.
3. Wait for the file, then download it. It can include **connected extra replication
   servers**.
4. Check its time and contents, then protect it as private data.
5. Collect it from both sites if Support asks you to.

The appliance keeps up to **five bundles**. Creating another can remove the oldest, so save
any you need first. See [support bundles](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/troubleshooting-vsphere-replication/generate-vsphere-replication-support-bundle.html).

## Verify resolution

- The original error has gone, and every expected VM is listed
- The latest replica is usable, and meets its RPO
- All changed paths, certificates and site connections still work
- You've protected the support files, and removed any temporary access

---

## See also

- [vSphere Replication — Common Issues](../common-issues/)
- [vSphere Replication — Escalation](../escalation/)
