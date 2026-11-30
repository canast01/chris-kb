---
tags:
  - srm
  - backup-dr
description: "SRM quick reference: where to test, clean up and run recovery plans safely. It has no commands that start plans."
---
# SRM Cheat Sheet

*Applies to: Protection and Recovery 9.1. Menu names can differ in other SRM versions*

<div class="kb-summary">
Where to test, clean up and run recovery plans safely. It has no commands that start plans.
</div>
![SRM Cheat Sheet](../../assets/reference-cheat-sheets-srm.svg)

!!! danger "Don't use the old commands from this page"
    The old block tried a **test, cleanup, real migration and reprotect in one go**. The
    commands weren't verified. Remove any saved copies and pause jobs that use them, but
    **don't stop one that's already running**.

## Recovery plan actions

Use the Site Recovery interface, and check the plan name and action on every screen.

| Action | What it does |
|---|---|
| **Test** | Tests the plan. **Custom steps can still change production**. Follow the [safe test steps](../../virtualization/vmware/products/srm/operations/procedures.md#safe-recovery-test) |
| **Cleanup** | Cleans up after a test. It must succeed before another test or a real recovery |
| **Run** | **Starts a real recovery.** Get approval first |
| **Reprotect** | Reverses protection after a recovery. Check [Broadcom's requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/reprotecting-virtual-machines-after-a-recovery/preconditions-for-performing-reprotection.html) first |

See Broadcom's guides to [testing a plan](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/testing-a-recovery-plan.html) and [running a plan](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/performing-a-planned-migration-or-disaster-recovery-by-running-a-recovery-plan.html).

## See also

- [SRM Operations](../../../virtualization/vmware/products/srm/operations/procedures/)
- [SRM Troubleshooting](../../../virtualization/vmware/products/srm/troubleshooting/common-issues/)
