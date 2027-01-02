---
tags:
  - vmware
  - vsphere-replication
description: "How to replicate VMs, check their recovery points and plan safe recovery."
---
# vSphere Replication

<div class="kb-summary">
How to replicate VMs, check their recovery points and plan safe recovery.

*Applies to: vSphere Replication 9.0.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, integrations, and design standards.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Planning, setting up both sites, protecting a test VM and testing safely.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Checks, replication, safe tests, recovery, upgrades and backups.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Authentication, access control, encryption, and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Common issues, diagnostics, and escalation.</span>
</a>

</div>

## In one picture

```d2
direction: down

check_both_sites: "Check both sites" {shape: rectangle}
replicate_each_vm: "Replicate each VM" {shape: rectangle}
check_its_recovery_point: "Check its recovery point" {shape: rectangle}
test_with_a_recovery_plan: "Test with a recovery plan" {shape: rectangle}
recover_only_if_approved: "Recover only if approved" {shape: rectangle}

check_both_sites -> replicate_each_vm
replicate_each_vm -> check_its_recovery_point
check_its_recovery_point -> test_with_a_recovery_plan
test_with_a_recovery_plan -> recover_only_if_approved
```

