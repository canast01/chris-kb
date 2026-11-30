---
tags:
  - architecture
  - vmware
  - vsphere-replication
description: "How to plan RPOs, bandwidth, storage, limits and recovery for vSphere Replication."
---
# vSphere Replication — Design Standards

<div class="kb-summary">
How to plan RPOs, bandwidth, storage, limits and recovery for vSphere Replication.

*Applies to: vSphere Replication 9.0.x*
</div>
![vSphere Replication — Design Standards](../../../../../assets/virtualization-vmware-vsphere-replication-architecture-desig.svg)

```d2
direction: down

set_each_vm_recovery_target: "Set each VM recovery target" {shape: rectangle}
measure_changes_and_bandwidth: "Measure changes and bandwidth" {shape: rectangle}
check_limits_and_storage: "Check limits and storage" {shape: rectangle}
test_under_load: "Test under load" {shape: rectangle}
leave_room_for_failures: "Leave room for failures" {shape: rectangle}

set_each_vm_recovery_target -> measure_changes_and_bandwidth
measure_changes_and_bandwidth -> check_limits_and_storage
check_limits_and_storage -> test_under_load
test_under_load -> leave_room_for_failures
```

## Product Limits

- One vSphere Replication appliance for each vCenter
- By default, each new appliance can manage up to **500 replications**. Version 9.0 can
  support up to **5,000** with extra configuration
- Version 9.0 can support a **5-minute RPO for up to 500 VMs**, depending on bandwidth and
  change rate. vVols has a lower limit
- Check the maximums for your exact version. Don't multiply old sizing numbers by the
  number of servers

See [operational limits](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/vsphere-replication-system-requirements/operational-limits-of-vsphere-replication.html).

## Bandwidth Planning

Measure each VM's **changed data during its RPO window**, including busy periods. Add the
first copies, recovery, other traffic and room for growth. Broadcom suggests assuming about
**70% of a link** is available for replication.

For example, a 4 GB replication in one hour can fill a **10 Mb link**, even without other
traffic. That leaves no spare bandwidth to meet the RPO. A day's total changes **aren't** the
same as one RPO window's changes. See
[bandwidth requirements](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/vsphere-replication-system-requirements/bandwidth-requirements-for-vsphere-replication.html).

There's **no fixed minimum latency requirement**. Delay, lost packets and out-of-order
traffic can still cause RPO violations. Test using your own network.

## RPO Selection

| RPO | What to check |
|---|---|
| Under 5 minutes | Enhanced replication, plus an ACC or Site Recovery subscription |
| 5 minutes | Supported storage and version limits, along with enough bandwidth |
| Under 15 minutes with OS quiescing | **Not supported** |
| Longer | Whether losing that much data is acceptable |

Agree how much data each app can lose. Don't choose an RPO only because the product allows it.

## Target Storage

Allow for replicas, growth, temporary data, saved recovery points and failed hosts.
Set alerts before storage fills up. Check whether the target hosts can access **every** disk.
Thin disks can run out of space too. Test with your own change rates and retention settings.

## Networks and Security

Choose the replication mode first, then use the [correct ports](ports.md#replication-traffic).
Only use jumbo frames if **every device on the path** supports them. Don't assume that a
private network means you don't need encryption.

## Recovery Design

Keep protected backups outside the replication path. Plan for DNS, sign-in, encryption keys,
licensing, network access and app order at the recovery site. Test with a
[recovery plan](../operations/procedures.md#safe-recovery-test), not vSphere Replication's Recover wizard.

---

## See also

- [vSphere Replication — How It Works](../how-it-works/)
- [vSphere Replication — Deploy](../../deploy/)
