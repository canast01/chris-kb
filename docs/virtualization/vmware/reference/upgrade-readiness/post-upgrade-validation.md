---
tags:
  - reference
description: "Complete all items after every upgrade (vCenter, ESXi, vSAN, NSX, VxRail). Document evidence for the change record."
---
# Post-Upgrade Validation (Virtualization)


<div class="kb-summary">
Complete all items after every upgrade (vCenter, ESXi, vSAN, NSX, VxRail). Document evidence for the change record.

*Applies to: vSphere 7.x / 8.x*
</div>
![Post-Upgrade Validation (Virtualization)](../../../../assets/virtualization-vmware-reference-upgrade-readiness-post-upgra.svg)




```d2
direction: right

plan: "Plan" {shape: oval}
immediate_validation_within_15_minut: "Immediate Validation (within 15 minutes of upgrade\ncompletio" {shape: rectangle}
vcenter_health: "vCenter Health" {shape: rectangle}
cluster_ha_and_drs: "Cluster HA and DRS" {shape: rectangle}
vsan_validation_if_applicable: "vSAN Validation (if applicable)" {shape: rectangle}
nsx_validation_if_nsx_was_upgraded_o: "NSX Validation (if NSX was upgraded or touched)" {shape: rectangle}
vxrail_validation_if_applicable: "VxRail Validation (if applicable)" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> immediate_validation_within_15_minut
immediate_validation_within_15_minut -> vcenter_health
vcenter_health -> cluster_ha_and_drs
cluster_ha_and_drs -> vsan_validation_if_applicable
vsan_validation_if_applicable -> nsx_validation_if_nsx_was_upgraded_o
nsx_validation_if_nsx_was_upgraded_o -> vxrail_validation_if_applicable
vxrail_validation_if_applicable -> validate
```

## Immediate Validation (within 15 minutes of upgrade completion)

```powershell
# 1. Confirm vCenter is reachable and version is correct
(Get-View ServiceInstance).Content.About.Version
(Get-View ServiceInstance).Content.About.Build

# 2. All hosts connected
Get-VMHost | Where-Object {$_.ConnectionState -ne "Connected"} | Select-Object Name, ConnectionState

# 3. No unexpected VM power state changes
Get-VM | Where-Object {$_.PowerState -ne "PoweredOn" -and $_.PowerState -ne "PoweredOff"} | Select-Object Name, PowerState
```

## vCenter Health

- [ ] Login to vCenter with SSO admin credentials: `administrator@vsphere.local`
- [ ] vCenter version shows target build number (Administration → About)
- [ ] vCenter services all running: Administration → Deployments → System Configuration → vCenter Server → Services
- [ ] Identity source connected: Administration → Single Sign On → Configuration → Identity Sources — `Connected`
- [ ] vSphere Client loads without certificate errors

## Cluster HA and DRS

```powershell
Get-Cluster | Select-Object Name, HAEnabled, HAAdmissionControlEnabled, DrsEnabled, DrsAutomationLevel
```

- [ ] HA re-enabled and showing green
- [ ] DRS re-enabled in correct automation level
- [ ] No `HA error` events on any host (check host Events tab)

## vSAN Validation (if applicable)

```bash
# On any cluster host
esxcli vsan health cluster list                    # Every test should be green
esxcli vsan debug resync summary get               # Should show no active resync
esxcli vsan debug object health summary get        # Every row except healthy should be 0
```

## NSX Validation (if NSX was upgraded or touched)

```bash
# SSH to NSX Manager
get cluster status        # STABLE
get services              # All core services running
get edge-clusters         # All edge clusters healthy

# Verify edge BGP sessions
get bgp neighbor summary  # All peers Established
```

## VxRail Validation (if applicable)

```bash
# VxRail Manager
# Log in to VxRail Manager → Cluster → Health
# All nodes should show "Healthy"
# VxRail version should reflect the upgrade target
```

## Aria Suite Validation (if LCM-managed)

- [ ] Log in to LCM: all environments show green health
- [ ] Log in to Aria Operations: collection state `OK` for all adapters
- [ ] Log in to Aria Automation: service health page shows all services running

## Backup Validation

```powershell
# Check if backup jobs can still enumerate VMs (Veeam example)
# Run a "Quick Backup" on a non-critical VM to confirm backup proxy connectivity is intact
```

- [ ] Trigger a test backup of one non-critical VM — confirm it completes successfully
- [ ] Confirm monitoring agents are still collecting from all hosts

## Performance Baseline

Capture post-upgrade versions for CMDB update and future reference:

```powershell
# Capture all component versions
Get-VMHost | Select-Object Name, Version, Build | Sort-Object Name | Export-Csv -Path /tmp/host_versions_$(Get-Date -Format yyyyMMdd).csv

# vCenter version
(Get-View ServiceInstance).Content.About | Select-Object Version, Build

# NSX version (SSH to NSX Manager)
# get version
```

## Change Record Closure

- [ ] All hosts connected: confirmed
- [ ] Target build numbers verified on all components
- [ ] HA/DRS re-enabled and healthy
- [ ] vSAN health green
- [ ] NSX cluster stable
- [ ] Test backup completed successfully
- [ ] Monitoring collecting data
- [ ] Application owner sign-off received
- [ ] Snapshots removed after 48-hour validation period (schedule snapshot deletion reminder)
- [ ] Component version table updated in CMDB
