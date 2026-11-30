---
tags:
  - operations
  - powercli
  - vmware
description: "Read-only checks for hosts, HA, VMs, snapshots and datastores."
---
# PowerCLI — Health Checks

<div class="kb-summary">
Read-only checks for hosts, HA, VMs, snapshots and datastores.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

check_the_vcenter_and_cluster: "Check the vCenter and cluster" {shape: rectangle}
run_the_read_only_script: "Run the read-only script" {shape: rectangle}
review_each_problem: "Review each PROBLEM" {shape: rectangle}
never_treat_unknown_as_healthy: "Never treat UNKNOWN as healthy" {shape: rectangle}
check_alarms_and_vsan: "Check alarms and vSAN" {shape: rectangle}

check_the_vcenter_and_cluster -> run_the_read_only_script
run_the_read_only_script -> review_each_problem
review_each_problem -> never_treat_unknown_as_healthy
never_treat_unknown_as_healthy -> check_alarms_and_vsan
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

## Run This Routine

Save [vsphere_health.ps1](scripts.md#vsphere_healthps1), then run it with PowerShell 7. It
asks you to sign in. `-ExpectedHosts` is how many hosts the cluster **should** have:

```bash
# Use your own vCenter, cluster and host count
pwsh -NoProfile -File ./vsphere_health.ps1 -Server vc.example.com -Cluster Production -ExpectedHosts 2
echo "Result: $?"
```

```text title="Example output (test data)"
Read: 2 hosts, 1 VMs, 1 snapshots, 1 datastores
PROBLEM: host esx2: Maintenance
PROBLEM: VM vm1: snapshot 'before-patch' is over 7 days old
RESULT: PROBLEM
Result: 2
```

In this example, a host in maintenance mode and an old snapshot are both problems. During
planned work, the host may be expected, but **check it before you go on**.

## Individual Checks

`$conn` is one vCenter connection. See
[Sign in](../security/authentication.md#sign-in). If a command fails or lists nothing, that
**doesn't mean everything's healthy**:

```powershell
Get-VMHost -Server $conn -ErrorAction Stop | Select-Object Name, ConnectionState, Version
Get-Cluster -Server $conn -ErrorAction Stop | Select-Object Name, HAEnabled, DrsEnabled, VsanEnabled
Get-Datastore -Server $conn -ErrorAction Stop | Select-Object Name, State, CapacityGB, FreeSpaceGB
```

For vSAN, read the **full results**, and check vSAN health in the vSphere Client too. Without
`-UseCache`, this runs a full health check, which can take longer:

```powershell
$cluster = @(Get-Cluster -Name 'Production' -Server $conn | Where-Object Name -eq 'Production')
if ($cluster.Count -ne 1) { throw "Found $($cluster.Count) clusters" }
Test-VsanClusterHealth -Cluster $cluster[0] -UseCache -Server $conn | Format-List *
```

Cached results can be out of date, so check when they were collected.

## Verify

- The vCenter, cluster and host count are correct
- The script returned `0`
- There are no unreviewed alarms, vSAN warnings or backup failures

---

## See also

- [PowerCLI — Common Issues](../../troubleshooting/common-issues/)
- [PowerCLI — Procedures](../procedures/)
- [PowerCLI — CLI Reference](../cli-reference/)
