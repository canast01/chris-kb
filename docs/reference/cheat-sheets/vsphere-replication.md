---
tags:
  - vsphere-replication
  - backup-dr
description: "A quick guide to checking and recovering vSphere Replication VMs safely."
---
# vSphere Replication Cheat Sheet

*Applies to: vSphere Replication 9.0.x*

<div class="kb-summary">
A quick guide to checking and recovering vSphere Replication VMs safely.
</div>

```d2
direction: down

check_both_sites: "Check both sites" {shape: rectangle}
check_each_vm_and_rpo: "Check each VM and RPO" {shape: rectangle}
test_a_recovery_plan: "Test a recovery plan" {shape: rectangle}
clean_up: "Clean up" {shape: rectangle}
recover_only_if_approved: "Recover only if approved" {shape: rectangle}

check_both_sites -> check_each_vm_and_rpo
check_each_vm_and_rpo -> test_a_recovery_plan
test_a_recovery_plan -> clean_up
clean_up -> recover_only_if_approved
```

!!! danger "The old commands were unsafe"
    Their PowerCLI commands **weren't in the official list we checked**. The REST examples
    exposed passwords and turned off certificate checks, and their addresses didn't match
    Broadcom's guide. If a listed password was real, **change it**.

## Quick Checks

| Task | Where to start |
|---|---|
| Check replication | **Site Recovery → the site pair → Replications and Issues**. Check both sites and the full VM list |
| Check the latest replica | Open the replication, then compare its latest replica time with the approved RPO |
| Protect a new VM | [Configure replication](../../virtualization/vmware/products/vsphere-replication/operations/procedures.md#configure-replication-for-a-vm) |
| Test recovery | [Safe recovery test](../../virtualization/vmware/products/vsphere-replication/operations/procedures.md#safe-recovery-test), followed by **Cleanup** |
| Recover a VM | [Real recovery](../../virtualization/vmware/products/vsphere-replication/operations/procedures.md#recover-a-vm). Needs approval. **Recover isn't a test** |
| Stop replication | [Stop replication](../../virtualization/vmware/products/vsphere-replication/operations/procedures.md#stop-replication). It can delete replica and seed disks |
| Check ports | [Ports](../../virtualization/vmware/products/vsphere-replication/architecture/ports.md#replication-traffic). Legacy and Enhanced are different |

If a check fails, mark it **UNKNOWN**. Don't remove a replication, start Recover or reset
CBT to clear an error.

## See also

- [vSphere Replication Operations](../../../virtualization/vmware/products/vsphere-replication/operations/procedures/)
- [vSphere Replication Troubleshooting](../../../virtualization/vmware/products/vsphere-replication/troubleshooting/common-issues/)
