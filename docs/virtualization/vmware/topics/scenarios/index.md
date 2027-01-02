---
tags:
  - scenarios
  - vmware
description: "Cross-product VMware scenarios: reactive troubleshooting and planned operational workflows."
---
# Scenarios

<div class="kb-summary">
Cross-product VMware scenarios: reactive troubleshooting and planned operational workflows. Each scenario traces an issue or task across multiple products, showing how vCenter, ESXi, vSAN, NSX, Aria, and VxRail interact.

*Applies to: vSphere 7.x / 8.x*
</div>

## Issues

<div class="kb-grid kb-grid-5">

<a class="kb-card" href="vm-performance-degraded/">
  <strong>VM Performance Degraded</strong>
  <span>ESXi esxtop → vSAN latency → NSX DFW → Aria Ops alert chain.</span>
</a>

<a class="kb-card" href="vm-inaccessible-ha-failover/">
  <strong>VM Inaccessible / HA Failover</strong>
  <span>What HA did, why a VM didn't start, how to start it safely.</span>
</a>

<a class="kb-card" href="vsan-disk-component-failure/">
  <strong>vSAN Disk or Component Failure</strong>
  <span>Alarm to rebuild, risk window, hardware replacement.</span>
</a>

<a class="kb-card" href="vmotion-failing/">
  <strong>vMotion Failing</strong>
  <span>MTU, EVC mode, licensing, network config diagnosis.</span>
</a>

<a class="kb-card" href="nsx-connectivity-broken/">
  <strong>NSX Connectivity Broken</strong>
  <span>DFW rules, segment config, T0/T1 routing, Aria Networks path trace.</span>
</a>

<a class="kb-card" href="esxi-host-disconnected/">
  <strong>ESXi Host Disconnected</strong>
  <span>VMs first, then network, port 902, time, agents.</span>
</a>

<a class="kb-card" href="forgotten-root-password/">
  <strong>Forgotten Root Password</strong>
  <span>Back into vCenter or ESXi, without a new installation.</span>
</a>

<a class="kb-card" href="vcenter-down/">
  <strong>vCenter Down / Unreachable</strong>
  <span>What still works, and which layer failed.</span>
</a>

<a class="kb-card" href="ntp-drift-sso-certificate/">
  <strong>NTP Drift / SSO and Certificate Errors</strong>
  <span>A wrong clock that looks like a login or certificate problem.</span>
</a>

<a class="kb-card" href="psod-esxi-kernel-panic/">
  <strong>PSOD — ESXi Kernel Panic</strong>
  <span>Screenshot, core dump, VMs back, cause.</span>
</a>

<a class="kb-card" href="vxrail-lcm-upgrade-failure/">
  <strong>VxRail LCM Upgrade Failure</strong>
  <span>Don't retry. See what's running, keep the logs, call Dell.</span>
</a>

<a class="kb-card" href="aria-ops-alert-storm/">
  <strong>Aria Ops Alert Storm</strong>
  <span>Find the first alert and the one cause behind hundreds.</span>
</a>

<a class="kb-card" href="nsx-edge-failure-bgp-down/">
  <strong>NSX Edge Failure / BGP Down</strong>
  <span>Edge HA, BGP peer state, T0 failover, upstream switch.</span>
</a>

<a class="kb-card" href="vsan-stretched-cluster-split-brain/">
  <strong>vSAN Stretched Cluster Split-Brain</strong>
  <span>Witness appliance, preferred site, forced recovery.</span>
</a>

<a class="kb-card" href="datastore-full-capacity-alarm/">
  <strong>Datastore Full / Capacity Alarm</strong>
  <span>Get space back safely, then find what filled it.</span>
</a>

<a class="kb-card" href="srm-replication-lag-rpo-violation/">
  <strong>SRM Replication Lag / RPO Violation</strong>
  <span>vSR status, bandwidth, RPO breach, failover decision.</span>
</a>

<a class="kb-card" href="storage-apd-datastore-inaccessible/">
  <strong>Storage APD — Datastore Inaccessible</strong>
  <span>APD or PDL, what HA does, how to recover.</span>
</a>

<a class="kb-card" href="vm-snapshot-consolidation-required/">
  <strong>VM Snapshot Consolidation Required</strong>
  <span>Consolidate safely, find the file lock, fix the backup.</span>
</a>

<a class="kb-card" href="ha-admission-control-breach/">
  <strong>HA Admission Control Breach</strong>
  <span>Not enough room for all VMs: what runs, what waits.</span>
</a>

<a class="kb-card" href="vsan-capacity-alarm/">
  <strong>vSAN Capacity Alarm</strong>
  <span>Capacity threshold breached — snapshot cleanup, storage vMotion, disk group expansion.</span>
</a>

<a class="kb-card" href="nsx-dfw-blocking-application-traffic/">
  <strong>NSX DFW Blocking Application Traffic</strong>
  <span>Traceflow to identify blocking rule, group membership fix, targeted allow rule.</span>
</a>

<a class="kb-card" href="vcf-sddc-manager-upgrade-stalled/">
  <strong>VCF SDDC Manager Upgrade Stalled</strong>
  <span>Failed precheck or failed upgrade, what to record, who to call.</span>
</a>

<a class="kb-card" href="host-profile-compliance-drift/">
  <strong>Host Profile Compliance Drift</strong>
  <span>What changed, who is right: the host or the profile.</span>
</a>

<a class="kb-card" href="vcenter-ha-failover/">
  <strong>vCenter HA — Passive Node Failover</strong>
  <span>Healthy, degraded or isolated: what to do.</span>
</a>

<a class="kb-card" href="vsan-witness-unreachable/">
  <strong>vSAN 2-Node — Witness Unreachable</strong>
  <span>Detect witness loss, restore connectivity or host, prevent unnecessary data rebuilds.</span>
</a>

<a class="kb-card" href="nsx-transport-node-prep-failed/">
  <strong>NSX Transport Node Prep Failed</strong>
  <span>Read exact error, remove conflicting VIBs, validate port reachability, retry cleanly.</span>
</a>

<a class="kb-card" href="vm-cpu-memory-contention/">
  <strong>VM CPU / Memory Contention — Balloon and Swap</strong>
  <span>Identify balloon vs swap pressure, resolve via DRS or vMotion, right-size allocations.</span>
</a>

</div>

## Tasks

<div class="kb-grid kb-grid-5">

<a class="kb-card" href="host-maintenance-patching/">
  <strong>Host Maintenance and Patching</strong>
  <span>Patch a cluster host by host, without stopping VMs.</span>
</a>

<a class="kb-card" href="capacity-planning/">
  <strong>Capacity Planning</strong>
  <span>Does it fit with one host missing, and when does it run out?</span>
</a>

<a class="kb-card" href="provision-new-workload/">
  <strong>Provision a New Workload</strong>
  <span>Size, storage policy, network, firewall groups, backup, owner.</span>
</a>

<a class="kb-card" href="certificate-expiry-rotation/">
  <strong>Certificate Expiry and Rotation</strong>
  <span>What breaks, the right order, and repairing the trust.</span>
</a>

<a class="kb-card" href="dr-test-planned-failover/">
  <strong>DR Test / Planned Failover</strong>
  <span>SRM/vSR test procedure, validation, failback.</span>
</a>

<a class="kb-card" href="add-esxi-host-to-cluster/">
  <strong>Add ESXi Host to Cluster</strong>
  <span>Join in maintenance mode, set up networks, test, then use it.</span>
</a>

<a class="kb-card" href="expand-vxrail-cluster/">
  <strong>Expand VxRail Cluster</strong>
  <span>Check that the node matches, add it with the wizard, check vSAN.</span>
</a>

<a class="kb-card" href="storage-vmotion-datastore-migration/">
  <strong>Storage vMotion / Datastore Migration</strong>
  <span>svMotion, policy reapply, old datastore decom.</span>
</a>

<a class="kb-card" href="nsx-microsegmentation-rollout/">
  <strong>NSX Microsegmentation Rollout</strong>
  <span>Watch traffic, check groups, test rules safely, then change one small group at a time.</span>
</a>

<a class="kb-card" href="enable-vsan-encryption/">
  <strong>Enable vSAN Encryption</strong>
  <span>KMS/NKP setup, encryption policy, full data rebuild, key backup.</span>
</a>

<a class="kb-card" href="vcenter-upgrade-failure/">
  <strong>vCenter Upgrade Failure / Rollback</strong>
  <span>Which stage failed, and how to go back to the old vCenter.</span>
</a>

</div>
