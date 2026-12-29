---
tags:
  - architecture
  - dell
description: "What RecoverPoint connects to: storage arrays, VMware Site Recovery Manager, vCenter, monitoring and its API."
---
# RecoverPoint — Integrations

<div class="kb-summary">
What RecoverPoint connects to, and who is in charge when it works with VMware Site Recovery Manager.

*Applies to: RecoverPoint 5.x. Some facts come from the 4.1 guides*
</div>

!!! warning "Check your exact product and version"
    There are two products: **RecoverPoint** (classic, with appliances called RPAs) and **RecoverPoint for VMs** (RP4VMs, with virtual appliances). Their steps differ. This page uses copies of the vendor's guides, **some of them old**. Nothing here was run on a real system.

```d2
direction: right
arr: "Storage array with a splitter"
rp: "RecoverPoint cluster"
vc: "vCenter"
srm: "Site Recovery Manager"
sra: "RecoverPoint adapter (SRA)"
mon: "Email, SNMP and syslog"
arr -> rp: "Copy of each write"
srm -> sra
sra -> rp: "Test and failover"
rp -> vc: "Reads VM details"
rp -> mon: "Alerts"
```

## Splitters

The **splitter** sends a copy of each write to RecoverPoint.

| Where it runs | Product |
|---|---|
| Inside the array | Older guides list VNX, VNXe3200 and VMAX. Unity is supported too |
| In the VPLEX layer | Arrays behind VPLEX, **including arrays from other vendors** |
| In VMware ESXi | **RecoverPoint for VMs only** |

XtremIO works through its own snapshots. **PowerMax isn't in the guides we checked**, so don't assume it's supported. Check Dell's support matrix for the exact array, its software and the RecoverPoint version **before** you buy or upgrade anything.

## VMware Site Recovery Manager (SRM)

SRM runs the recovery plan. The **SRA** lets it control RecoverPoint.

1. Check that your SRM, SRA and RecoverPoint versions work together
2. Set up RecoverPoint first, and check that the groups are replicating
3. Install the SRA on SRM at **both** sites: in the SRM appliance's management page, select **Storage Replication Adapters > New Adapter** and upload it
4. In the vSphere Client, open Site Recovery, choose the site pair, and select **Configure > Array Based Replication > Storage Replication Adapters > Rescan Adapters**
5. Under **Array Based Replication > Array Pairs**, click **Add** and give the details of both RecoverPoint clusters. Use a separate account, not `admin`
6. In RecoverPoint, let SRM manage each group that it protects
7. Run a **test** recovery, in an isolated network

!!! danger "Only one tool can be in charge of a group"
    When SRM manages a group, RecoverPoint **can only watch it**: you can't start image access or change its settings there. There's also a **maintenance mode**, which gives control back to RecoverPoint. **Set it back afterwards**, or SRM may not be able to recover the group. Check this setting before every test.

**If the adapter is missing after an SRM upgrade:** Broadcom's fix is to remove the RecoverPoint adapter in the SRM management page, then add it again.

## vCenter

RecoverPoint (classic) can show which VMs use a protected volume. It needs HTTPS (443) to vCenter. Use a **read-only** account if your version allows it. RecoverPoint for VMs uses vCenter for much more, so follow its own guide.

## Monitoring

RecoverPoint can send **email, SNMP and syslog** alerts. Its event log only keeps about **9,000 events** (4.1 guide), so send events to a separate log server.

Alerts only help if they arrive. **Also raise an alert when nothing has been heard from a cluster.**

## The API

RecoverPoint has an HTTPS API. The old examples here were removed, because **their addresses didn't match any source we could check**. Use Dell's API guide for your version, start with calls that only read, and test on a separate system. **An API call can start a failover.**

## Verify

- Every array and splitter is on Dell's support matrix
- SRM can see every group it protects, and a test recovery passed
- A test alert reached the right people

## See also

- [How It Works](how-it-works.md)
- [Ports](ports.md)
- [Procedures](../operations/procedures.md)
- [Broadcom: configure array managers](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/site-recovery-manager/8-8/site-recovery-manager-administration-8-8/replicating-virtual-machines/using-array-based-replication-with-srm/configure-array-based-replication/configure-array-managers.html)
