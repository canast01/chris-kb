---
tags:
  - architecture
  - srm
  - vmware
description: "How SRM protects VMs, and what happens during a test, planned migration, disaster recovery and reprotect."
---
# SRM — How It Works (VMware Platform)

<div class="kb-summary">
How Site Recovery Manager (SRM) protects VMs, and what happens during a test, planned migration, disaster recovery and reprotect.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

The details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), unless another guide is linked.

## Site Topology

```d2
direction: right

protected: Protected Site {
  vc_p: vCenter Server {shape: rectangle}
  srm_p: SRM Server {shape: rectangle}
  vms: Protected VMs {shape: rectangle}
  storage_p: Production Storage {shape: cylinder}
  vc_p -> srm_p
  srm_p -> vms: protect
  vms -> storage_p
}

recovery: Recovery Site {
  vc_r: vCenter Server {shape: rectangle}
  srm_r: SRM Server {shape: rectangle}
  placeholders: Placeholder VMs {shape: rectangle}
  storage_r: Recovery Storage {shape: cylinder}
  vc_r -> srm_r
  srm_r -> placeholders
}

protected.srm_p -> recovery.srm_r: SRM site pair
protected.storage_p -> recovery.storage_r: Replication (SRA / vSphere Replication)
```

SRM connects two sites. The **protected site** runs the VMs, and the **recovery site** is
where you recover them. Each site has its own vCenter and SRM server. Check the
[ports page](ports.md) before you change a firewall.

| Term | What it means |
|---|---|
| Site pair | The connected SRM servers at the two sites |
| Protection group | VMs or storage that SRM protects together |
| Recovery plan | The steps SRM follows to recover one or more protection groups |
| Inventory mapping | Where recovered VMs go, such as their networks, folders and resources |
| Array-based replication | The storage array copies the data. SRM uses a storage adapter (SRA) |
| vSphere Replication | Copies individual VMs and doesn't need an SRA |

## Placeholder VMs

For protection groups that use datastore groups, Virtual Volumes or vSphere Replication,
SRM adds a small **placeholder** VM at the recovery site for each protected VM. It has **no
disks** and isn't a full copy, but it reserves compute resources and a place in vCenter.

- In most recoveries and tests, SRM replaces placeholders with the recovered VMs.
  Array-based plans that use vMotion **live migrate the VMs and keep the placeholders**.
- Cleanup after a test powers off the recovered VMs and restores the placeholders.
- Planned migration and reprotect need a placeholder datastore at **both sites**.

!!! warning "Don't delete placeholders to clear an error"
    Find the cause first. If reprotect says placeholders need repair, check that the hosts
    can access the placeholder datastore. Fix it using the guide, then run reprotect again.
    The guide only says to remove a leftover placeholder **after** its protection group and
    recovery plan have **both** been deleted. See [known issues](../troubleshooting/known-issues.md).

## Recovery Types

| Type | What SRM does | Main risk |
|---|---|---|
| **Test** | Uses temporary storage snapshots and leaves the protected VMs running | **Custom steps can change production.** Plans can also suspend VMs at the recovery site |
| **Planned migration** | Tries to shut down the protected VMs and does a final sync. Starts the VMs at the recovery site. **If there's an error, it stops** so you can fix it and run it again | This is a **real move** |
| **Disaster recovery** | Tries to sync storage and shut down the protected VMs. **If it can't shut them down, it still starts their copies** | Both copies could be running, and recent changes could be lost |

Don't promise zero data loss. Check the replication status and the age of the recovered
data. **Forced recovery** is a separate option with more risk, so see the
[disaster recovery steps](../operations/procedures.md#run-a-disaster-recovery-protected-site-down).

## Test and Cleanup

Follow the [safe test steps](../operations/procedures.md#safe-recovery-test). An isolated
network **doesn't stop custom steps from reaching production**. Broadcom's
[custom steps guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html)
covers how they work. Make sure cleanup succeeds before another test or real recovery. It
may not undo changes made by custom steps.

## If Both Copies Are Running

If the protected site comes back after a disaster recovery, production VMs could be running
at **both sites**. This is called split-brain.

1. Keep users and apps away from the old copies. Don't delete or power off VMs until your
   incident lead has confirmed which copy has the right data.
2. Follow the [disaster recovery steps](../operations/procedures.md#run-a-disaster-recovery-protected-site-down)
   and the guide for your version. SRM detects split-brain. Running the plan again can
   **power off the VMs at the protected site**, so get approval first.

## Reprotect and Failback

After a recovery, the VMs **aren't protected** until reprotect succeeds. Reprotect reverses
the existing protection setup, so you don't rebuild the groups and plans by hand.

1. Make sure the original site is working, and inventory mappings exist at **both sites**.
2. After a **disaster recovery**, run a planned migration first. The old VMs must be off
   and their datastores unmounted before you reverse protection.
3. Only reprotect after a recovery finishes **with no errors**. Fix any errors and run the
   recovery again first. Check which copies are running and get approval each time.
4. Run reprotect, check that the data is in sync, then do a
   [safe test](../operations/procedures.md#safe-recovery-test).
5. To move back, run a **planned migration**, then reprotect again. Get approval for each
   step.

!!! danger "Ready doesn't mean reprotect worked"
    **Reprotect can't be undone**, and a plan can show **Ready** even if it had errors.
    Check its **history report** and fix every error, or some VMs might fail to recover.
    In 9.0, reprotect can also switch VMs to enhanced replication. Check its
    [ports](ports.md#vsphere-replication-connections) first.

!!! warning "Don't resize a recovered VM's disks before reprotect"
    If a VM uses vSphere Replication, changing its disk size after recovery makes
    **reprotect fail**.

Custom steps made for one site may be wrong after the direction changes. **Review them
again after every reprotect.**

## VMware Tools

SRM uses VMware Tools to check that recovered VMs are running, and to shut down protected
VMs cleanly. If a VM can't use VMware Tools, change its recovery settings first so SRM
doesn't wait for it and **skips the guest shutdown**. Find out what that could do to its
data.

---

## See also

- [SRM — Design Standards](../design-standards/)
- [SRM — Deploy](../../deploy/)
- [SRM — Integrations](../integrations/)
