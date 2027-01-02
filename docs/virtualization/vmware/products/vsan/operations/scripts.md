---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "One read-only PowerCLI check for vSAN: health, space, copying and storage policies, that also says when the check itself failed."
---
# vSAN — Scripts

<div class="kb-summary">
One script that only reads. It looks at health, space, copying and storage policies, and says so if the check itself failed.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

!!! danger "Stop using the old scripts from this page"
    - **Space report and forecast:** they read fields that don't exist, such as `UsedCapacityGB`. So their numbers were wrong or empty
    - **Policy report and repair:** they used options that don't exist, so they stopped with an error
    - **All PowerShell scripts** switched off the certificate check before they sent the password

## Before you begin

- **PowerShell 7** with PowerCLI: [install it](../../powercli/deploy/index.md)
- **An account that can only read.** Never use an administrator in a script
- **A valid vCenter certificate.** The script stops if it isn't valid. Don't switch that check off

!!! note "What was checked"
    The script passed 33 tests with **fake** commands on PowerShell 7.7. It **wasn't run on a real vCenter**. Try it on a test system first. All commands and field names were compared with [Broadcom's list](https://developer.broadcom.com/powercli/latest/products/vmwarevsphereandvsan).

## vsan_health.ps1

| Result | Means |
|---|---|
| `0` | Nothing found |
| `2` | There's a problem. Read the lines |
| `3` | **The check couldn't finish.** Don't treat this as healthy |

```powershell title="vsan_health.ps1"
<#
.SYNOPSIS
Read-only vSAN cluster check. It never changes vCenter or vSAN.
Result codes: 0 = OK, 2 = PROBLEM, 3 = UNKNOWN. Treat any other code as UNKNOWN.
Run it in a new PowerShell 7 window.
#>
param(
    [Parameter(Mandatory)] [string] $Server,
    [Parameter(Mandatory)] [string] $Cluster,
    [ValidateRange(1, 99)] [int] $UsedPercent = 70,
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
    if (-not $c.VsanEnabled) { throw 'vSAN is not turned on in this cluster' }

    # 1. vSAN's own health tests
    $health = @(Test-VsanClusterHealth -Cluster $c @on)
    $status = if ($health.Count -eq 1) { "$($health[0].OverallHealthStatus)" } else { '' }
    if ($status -in 'yellow', 'red', 'warning', 'failed') { $problems.Add("health: $status. $($health[0].OverallHealthDescription)") }
    elseif ($status -notin 'green', 'passed') { $unknowns.Add("health: no clear status ('$status')") }

    # 2. Space
    $space = @(Get-VsanSpaceUsage -Cluster $c @on)
    if ($space.Count -ne 1 -or -not ($space[0].CapacityGB -gt 0) -or $null -eq $space[0].FreeSpaceGB) { $unknowns.Add('space: no valid size') }
    else {
        $used = 100 * (1 - $space[0].FreeSpaceGB / $space[0].CapacityGB)
        if ($used -lt 0 -or $used -gt 100) { $unknowns.Add('space: no valid size') }
        elseif ($used -ge $UsedPercent) { $problems.Add(('space: {0:N1}% used' -f $used)) }
        else { 'Space: {0:N1}% used' -f $used }
    }

    # 3. Data that vSAN is still copying
    $sync = @(Get-VsanResyncingOverview -Cluster $c @on)
    if ($sync.Count -ne 1 -or $null -eq $sync[0].TotalObjectsToSync) { $unknowns.Add('resync: no answer') }
    elseif ($sync[0].TotalObjectsToSync -gt 0) { $problems.Add(('resync: {0} objects, {1:N1} GB to go' -f $sync[0].TotalObjectsToSync, $sync[0].TotalDataToSyncGB)) }

    # 4. Does each VM and disk still follow its storage policy?
    $vms = @(Get-VM -Location $c @on)
    if ($vms.Count -eq 0) { $unknowns.Add('policies: no VMs were listed. Check your access') }
    else {
        $items = @(Get-SpbmEntityConfiguration -VM $vms @on)
        $disks = @(Get-HardDisk -VM $vms @on)
        if ($disks.Count) { $items += @(Get-SpbmEntityConfiguration -HardDisk $disks @on) }
        if ($items.Count -lt $vms.Count + $disks.Count) { $unknowns.Add('policies: some VMs or disks gave no answer') }
        foreach ($i in $items) {
            $s = "$($i.ComplianceStatus)"
            if ($s -in 'nonCompliant', 'outOfDate') { $problems.Add("policy: $($i.Entity) is $s") }
            elseif ($s -notin 'compliant', 'notApplicable') { $unknowns.Add("policy: $($i.Entity) has no clear status ('$s')") }
        }
        "Read: $($vms.Count) VMs, $($disks.Count) disks"
    }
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
# Use your own vCenter and cluster. It asks for your password
pwsh -NoProfile -File ./vsan_health.ps1 -Server vc.example.com -Cluster Production
echo "Result: $?"
```

```text title="Example output (test data)"
Read: 1 VMs, 1 disks
PROBLEM: space: 74.6% used
PROBLEM: policy: Hard disk 1 is nonCompliant
RESULT: PROBLEM
Result: 2
```

- **It looks at one cluster** and doesn't check hosts, snapshots or other datastores. For those, use [vsphere_health.ps1](../../powercli/operations/scripts.md#vsphere_healthps1)
- **70% used** is only the script's own limit. Change it with `-UsedPercent`. [vSAN's own limits](../architecture/resync-mechanics.md) depend on your settings
- **Copying after maintenance is normal.** Look again later. If the number doesn't go down, check the health tests

## Repair a Storage Policy

A VM or disk that is `nonCompliant` often lacks something: a host, a disk or space. **Fix that first.** Then follow [Remediate Non-Compliant Objects](storage-policies.md#remediate-non-compliant-objects). Don't do it for all VMs at once, because each one can start a lot of copying.

## See the Growth

One check can't tell you when the cluster will be full. Write down the used space each week, or look at **Cluster → Monitor → vSAN → Capacity → Capacity History**.

## Verify

- A test with a wrong cluster name returns `3`
- Your monitoring alerts on `2`, `3` and any other unexpected result

---

## See also

- [vSAN — Health Checks](health-checks.md)
- [vSAN — CLI Reference](cli-reference.md)
- [vSAN — Procedures](procedures.md)
