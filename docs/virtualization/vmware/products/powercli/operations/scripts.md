---
tags:
  - operations
  - powercli
  - vmware
description: "A tested, read-only vSphere health check, with warnings about the old scripts."
---
# PowerCLI — Scripts

<div class="kb-summary">
A tested, read-only vSphere health check, with warnings about the old scripts.

*Applies to: VCF PowerCLI 9.1*
</div>
![PowerCLI — Scripts](../../../../../assets/virtualization-vmware-powercli-operations-scripts.svg)

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

!!! danger "Stop using the old scripts from this section"
    - **Snapshot cleanup:** `-RemoveChildren` could also **delete newer snapshots**
    - **Health check:** it could report success **even when it couldn't read vCenter**
    - **Reports:** some turned off certificate checks before they signed in. Check your
      settings with `Get-PowerCLIConfiguration`

## vsphere_health.ps1

This checks one cluster's HA setting, hosts, disk consolidation, snapshots and datastores.
It **never changes vCenter**. It passed 37 tests with fake commands on PowerShell 7.7, but
**wasn't run on a real vCenter**.

| Result | Meaning |
|---|---|
| `0` | These checks passed |
| `2` | There's a problem. Some checks may also be `UNKNOWN` |
| `3` | A check couldn't be completed. **Don't treat this as healthy** |
| Anything else | Treat it as `UNKNOWN` |

- It needs the cluster's exact name and the number of hosts it **should** have
- It stops if vCenter's certificate isn't valid, and closes only its own connection
- If it can't see any hosts, VMs or datastores, the result is `UNKNOWN`, so it isn't
  suitable for an empty cluster
- It can only check what your account can see. It **doesn't check** vSAN, alarms,
  performance, networks, apps or backups

```powershell
<#
.SYNOPSIS
Read-only vSphere cluster health check. It never changes vCenter.
Result codes: 0 = OK, 2 = PROBLEM, 3 = UNKNOWN. Treat any other code as UNKNOWN.
Run it in a new PowerShell 7 window.
#>
param(
    [Parameter(Mandatory)] [string] $Server,
    [Parameter(Mandatory)] [string] $Cluster,
    [Parameter(Mandatory)] [ValidateRange(1, 10000)] [int] $ExpectedHosts,
    [ValidateRange(1, 3650)] [int] $SnapshotDays = 7,
    [ValidateRange(1, 99)] [int] $DatastorePercent = 80,
    [pscredential] $Credential
)
$ErrorActionPreference = 'Stop'
$problems = [System.Collections.Generic.List[string]]::new()
$unknowns = [System.Collections.Generic.List[string]]::new()
$conn = $null

try {
    # This session only: never connect if the certificate isn't valid
    Set-PowerCLIConfiguration -Scope Session -InvalidCertificateAction Fail -Confirm:$false | Out-Null
    $login = @{ Server = $Server; NotDefault = $true; ErrorAction = 'Stop' }
    if ($Credential) { $login.Credential = $Credential }
    $conn = Connect-VIServer @login
    if (@($conn).Count -ne 1 -or -not $conn.IsConnected) { throw 'not connected to exactly one server' }
    $on = @{ Server = $conn; ErrorAction = 'Stop' }

    # Compare the exact name, because PowerCLI accepts wildcards
    $found = @(Get-Cluster @on | Where-Object { $_.Name -eq $Cluster })
    if ($found.Count -ne 1) { throw "found $($found.Count) clusters with that exact name" }
    $c = $found[0]
    if ($c.HAEnabled -isnot [bool]) { $unknowns.Add('HA: no status') }
    elseif (-not $c.HAEnabled) { $problems.Add('HA is turned off') }

    $vmHosts = @(Get-VMHost -Location $c @on)
    if ($vmHosts.Count -eq 0) { $unknowns.Add('hosts: none were listed') }
    elseif ($vmHosts.Count -ne $ExpectedHosts) { $problems.Add("hosts: found $($vmHosts.Count), expected $ExpectedHosts") }
    foreach ($h in $vmHosts) {
        $state = "$($h.ConnectionState)"
        if (-not $state) { $unknowns.Add("host $($h.Name): no connection state") }
        elseif ($state -ne 'Connected') { $problems.Add("host $($h.Name): $state") }
    }

    $vms = @(Get-VM -Location $c @on)
    if ($vms.Count -eq 0) { $unknowns.Add('VMs: none were listed. Check your access') }
    $cutoff = (Get-Date).AddDays(-$SnapshotDays)
    $snapCount = 0
    foreach ($vm in $vms) {
        $need = $vm.ExtensionData.Runtime.ConsolidationNeeded
        if ($need -isnot [bool]) { $unknowns.Add("VM $($vm.Name): no consolidation status") }
        elseif ($need) { $problems.Add("VM $($vm.Name): needs disk consolidation") }
        foreach ($s in @(Get-Snapshot -VM $vm @on)) {
            if ($null -eq $s) { continue }
            $snapCount++
            if ($s.Created -isnot [datetime]) { $unknowns.Add("VM $($vm.Name): a snapshot has no date") }
            elseif ($s.Created -lt $cutoff) { $problems.Add("VM $($vm.Name): snapshot '$($s.Name)' is over $SnapshotDays days old") }
        }
    }

    $stores = @(Get-Datastore -RelatedObject $c @on)
    if ($stores.Count -eq 0) { $unknowns.Add('datastores: none were listed') }
    foreach ($d in $stores) {
        $state = "$($d.State)"
        if (-not $state) { $unknowns.Add("datastore $($d.Name): no state") }
        elseif ($state -ne 'Available') { $problems.Add("datastore $($d.Name): $state") }
        if (-not ($d.CapacityGB -gt 0) -or $null -eq $d.FreeSpaceGB) { $unknowns.Add("datastore $($d.Name): no valid size"); continue }
        $used = 100 * (1 - $d.FreeSpaceGB / $d.CapacityGB)
        if ($used -lt 0 -or $used -gt 100) { $unknowns.Add("datastore $($d.Name): no valid size") }
        elseif ($used -ge $DatastorePercent) { $problems.Add(('datastore {0}: {1:N1}% used' -f $d.Name, $used)) }
    }
    "Read: $($vmHosts.Count) hosts, $($vms.Count) VMs, $snapCount snapshots, $($stores.Count) datastores"
    if ($c.VsanEnabled) { 'NOTE: this cluster uses vSAN. Check its health separately' }
}
catch { $unknowns.Add("the check stopped: $($_.Exception.Message)") }
finally {
    # Close only this script's connection
    if ($conn) {
        try { Disconnect-VIServer -Server $conn -Confirm:$false -ErrorAction Stop | Out-Null }
        catch { $unknowns.Add('could not disconnect. Check for an open session') }
    }
}

foreach ($x in $problems) { "PROBLEM: $x" }
foreach ($x in $unknowns) { "UNKNOWN: $x" }
if ($problems.Count) { 'RESULT: PROBLEM' + $(if ($unknowns.Count) { ' (some checks are also UNKNOWN)' }); exit 2 }
if ($unknowns.Count) { "RESULT: UNKNOWN. Don't treat this as healthy"; exit 3 }
'RESULT: OK (these checks only)'
exit 0
```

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

## VM Inventory Report

This lists what your account can see. It **isn't a backup**:

```powershell
$conn = Connect-VIServer -Server vc.example.com -NotDefault -ErrorAction Stop
try {
    $vms = @(Get-VM -Server $conn -ErrorAction Stop)
    if ($vms.Count -eq 0) { throw 'No VMs were listed. Check your access' }
    $vms | Select-Object Name, Id, PowerState, NumCpu, MemoryGB |
        Export-Csv -Path ./vm-inventory.csv -NoTypeInformation -NoClobber -ErrorAction Stop
    "Exported $($vms.Count) VMs"
}
finally { Disconnect-VIServer -Server $conn -Confirm:$false }
```

## Snapshot Audit

Use the health check to find old snapshots. To review or remove one, use
[Remove one snapshot](procedures.md#remove-one-snapshot). Don't delete snapshots in bulk.

## Verify

- The script matches the one on this page, and its cluster and host count are right
- A test with the wrong cluster name returns `3`
- Your monitoring alerts on `2`, `3` and any other unexpected result

---

## See also

- [PowerCLI — CLI Reference](../cli-reference/)
- [PowerCLI — Procedures](../procedures/)
