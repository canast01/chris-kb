---
tags:
  - esxi
  - operations
  - vmware
  - vsphere-8
description: "A read-only PowerCLI script that checks every ESXi host of a vCenter: status, sensors, storage paths, datastores, services and clock."
---
# ESXi — Scripts

<div class="kb-summary">
One read-only PowerCLI script that checks all the ESXi hosts of a vCenter. It needs no SSH and no root password.

*Applies to: ESX 9.x · ESXi 8.0 U3*
</div>

## Before you begin

- **Access:** *Read-only* in vCenter, on all hosts and datastores
- **Computer:** PowerShell 7 with VCF PowerCLI or VMware PowerCLI
- **Certificate:** your computer must trust the vCenter certificate. The script stops if it doesn't
- **Tested:** with fake commands that answer in the documented format, not with a real vCenter. Try it in a lab first

---

## Run It

```powershell
./esxi_health.ps1 -Server vc.example.com
"code: $LASTEXITCODE"
```

| Result | Code | What to do |
|---|---|---|
| `OK` | 0 | These checks found nothing. Other faults are still possible |
| `PROBLEM` | 2 | Read the `PROBLEM` lines and start with the first one |
| `UNKNOWN` | 3, or any other code | A check got no clear answer. **Never read this as healthy** |

## The Script

Save it as `esxi_health.ps1`:

```powershell
<#
.SYNOPSIS
Read-only check of the ESXi hosts that a vCenter manages. It never changes a host.
Result codes: 0 = OK, 2 = PROBLEM, 3 = UNKNOWN. Treat any other code as UNKNOWN.
Run it in a new PowerShell 7 window.
#>
param(
    [Parameter(Mandatory)] [string] $Server,
    [ValidateRange(1, 3600)] [int] $MaxDriftSeconds = 5,
    [pscredential] $Credential
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest   # a field that doesn't exist is an error, not an empty value
$problems = [System.Collections.Generic.List[string]]::new()
$unknowns = [System.Collections.Generic.List[string]]::new()
$conn = $null

function Test-Part([string] $Name, [scriptblock] $Code) {
    try { . $Code } catch { $unknowns.Add("${Name}: $($_.Exception.Message)") }
}

try {
    # This session only: never connect if the certificate isn't valid
    Set-PowerCLIConfiguration -Scope Session -InvalidCertificateAction Fail -Confirm:$false | Out-Null
    $login = @{ Server = $Server; NotDefault = $true; ErrorAction = 'Stop' }
    if ($Credential) { $login.Credential = $Credential }
    $conn = Connect-VIServer @login
    if (@($conn).Count -ne 1 -or -not $conn.IsConnected) { throw 'not connected to exactly one server' }
    $on = @{ Server = $conn; ErrorAction = 'Stop' }

    $all = @(Get-VMHost @on)
    if ($all.Count -eq 0) { throw 'no hosts were listed. Check your access' }

    foreach ($h in $all) {
        $n = $h.Name
        if ("$($h.ConnectionState)" -notin 'Connected', 'Maintenance') { $problems.Add("${n}: $($h.ConnectionState)"); continue }
        "Reading $n ($($h.ConnectionState), $($h.Version) build $($h.Build))"
        $view = $h.ExtensionData

        Test-Part "$n status" {
            $s = "$($view.OverallStatus)"
            if ($s -in 'yellow', 'red') { $problems.Add("${n}: vCenter shows $s") }
            elseif ($s -ne 'green') { $unknowns.Add("${n}: vCenter has no clear status ('$s')") }
            if ($view.Summary.RebootRequired) { $problems.Add("${n}: needs a reboot") }
        }
        Test-Part "$n sensors" {
            $sensors = @($view.Runtime.HealthSystemRuntime.SystemHealthInfo.NumericSensorInfo | Where-Object { $_ })
            if ($sensors.Count -eq 0) { $unknowns.Add("${n}: no hardware sensors were listed") }
            foreach ($x in $sensors) {
                if ($x.HealthState -and $x.HealthState.Key -in 'yellow', 'red') { $problems.Add("${n}: sensor $($x.Name) is $($x.HealthState.Key)") }
            }
            $read = @($sensors | Where-Object { $_.HealthState -and $_.HealthState.Key -in 'green', 'yellow', 'red' }).Count
            "  Sensors with a known state: $read of $($sensors.Count)"
            if ($sensors.Count -and -not $read) { $unknowns.Add("${n}: no sensor has a known state") }
        }
        Test-Part "$n paths" {
            $paths = @($view.Config.StorageDevice.MultipathInfo.Lun | Where-Object { $_ } | ForEach-Object { $_.Path } | Where-Object { $_ })
            if ($paths.Count -eq 0) { $unknowns.Add("${n}: no storage paths were listed") }
            foreach ($p in $paths) {
                if ($p.State -eq 'dead') { $problems.Add("${n}: path $($p.Name) is dead") }
                elseif ($p.State -notin 'active', 'standby') { $unknowns.Add("${n}: path $($p.Name) is '$($p.State)'") }
            }
            "  Storage paths: $($paths.Count)"
        }
        Test-Part "$n datastores" {
            $stores = @(Get-Datastore -VMHost $h @on)
            if ($stores.Count -eq 0) { $unknowns.Add("${n}: no datastores were listed") }
            foreach ($d in $stores) {
                $mount = @($d.ExtensionData.Host | Where-Object { "$($_.Key)" -eq "$($view.MoRef)" })
                if ($mount.Count -ne 1 -or $null -eq $mount[0].MountInfo.Accessible) { $unknowns.Add("${n}: datastore $($d.Name) gave no answer") }
                elseif (-not $mount[0].MountInfo.Accessible) { $problems.Add("${n}: can't reach datastore $($d.Name)") }
            }
        }
        Test-Part "$n services" {
            $services = @(Get-VMHostService -VMHost $h @on)
            $time = @($services | Where-Object { $_.Key -in 'ntpd', 'ptpd' })
            if ($time.Count -eq 0) { $unknowns.Add("${n}: no time service was listed") }
            elseif (-not @($time | Where-Object { $_.Running }).Count) { $problems.Add("${n}: no time service is running") }
            foreach ($x in $services | Where-Object { $_.Key -in 'TSM', 'TSM-SSH' -and $_.Running }) { $problems.Add("${n}: $($x.Label) is running. Is someone using it?") }
        }
        Test-Part "$n clock" {
            $before = [datetime]::UtcNow
            $clock = (Get-View -Id $view.ConfigManager.DateTimeSystem @on).QueryDateTime()
            $after = [datetime]::UtcNow
            # vSphere answers in UTC. Without a time zone in the answer, read it as UTC
            $clock = if ($clock.Kind -eq 'Unspecified') { [datetime]::SpecifyKind($clock, 'Utc') } else { $clock.ToUniversalTime() }
            $drift = if ($clock -lt $before) { ($before - $clock).TotalSeconds } elseif ($clock -gt $after) { ($clock - $after).TotalSeconds } else { 0 }
            if ($drift -gt $MaxDriftSeconds) { $problems.Add(('{0}: clock differs {1:N0} seconds from this computer' -f $n, $drift)) }
        }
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

## What It Checks

| Check | Problem when |
|---|---|
| Connection | vCenter has lost the host |
| Status | vCenter shows yellow or red, or the host needs a reboot |
| Sensors | a hardware sensor is yellow or red |
| Storage paths | a path is dead |
| Datastores | the host can't reach one |
| Services | no time service runs, or SSH or the ESXi Shell is on |
| Clock | it differs by over 5 seconds from your computer |

The clock check is only as good as your computer's own clock.

**Not checked:** network cards, patch level, certificates and VMs.

## Why Not over SSH?

- SSH needs `root` or another strong account. *Read-only* in vCenter is enough here.
- SSH should normally be off on ESXi hosts.
- One host at a time is slow, and a host that doesn't answer is easy to miss.

To look at **one** host with a fault, use the [ESXi command line](cli-reference.md).

## Change Settings

This script never changes a host. To set time servers or logging, follow the [ESXi procedures](procedures.md). For many hosts, use vSphere Configuration Profiles or host profiles.

## Verify

- The script shows a `Reading` line for each host that you expect
- Turn on SSH on a test host: the script must show `PROBLEM`. Turn it off again

---

## See also

- [ESXi — Health Checks](health-checks.md)
- [ESXi — CLI Reference](cli-reference.md)
- [ESXi — Procedures](procedures.md)
- [vCenter — Scripts](../../vcenter/operations/scripts.md)
