---
tags:
  - architecture
  - powershell
---
# PowerShell — Design Standards

```powershell
# List all approved verbs
Get-Verb | Sort-Object Group, Verb | Format-Table -AutoSize
```

```powershell
function Invoke-WidgetDeploy {
    [CmdletBinding()]
    param([string]$WidgetName)

    # Promote all errors to terminating within this scope
    $ErrorActionPreference = 'Stop'

    try {
        Write-Verbose "Starting deployment of $WidgetName"

        $result = Invoke-RestMethod -Uri "https://api.example.com/widgets/$WidgetName" `
                                    -Method Post `
                                    -ErrorAction Stop

        Write-Verbose "Deployment response: $($result.status)"
        return $result
    }
    catch [System.Net.Http.HttpRequestException] {
        # Specific exception type — PowerShell 7 web cmdlets throw HttpRequestException
        # (HTTP error responses arrive as its subclass Microsoft.PowerShell.Commands.HttpResponseException)
        Write-Error "Network error deploying $WidgetName`: $_" -ErrorAction Stop
    }
    catch [System.UnauthorizedAccessException] {
        Write-Error "Access denied for $WidgetName`: $_" -ErrorAction Stop
    }
    catch {
        # Catch-all for unexpected errors
        Write-Error "Unexpected error deploying $WidgetName`: $($_.Exception.Message)"
        throw  # Re-throw to preserve stack trace for caller
    }
    finally {
        # Always runs — use for cleanup regardless of success/failure
        Write-Verbose "Deployment attempt for $WidgetName complete"
    }
}
```
```powershell
# Windows PowerShell 5.1 only — the *-EventLog cmdlets were removed in PowerShell 7
# (use Get-WinEvent / New-WinEvent there): https://learn.microsoft.com/en-us/powershell/scripting/whats-new/differences-from-windows-powershell
# Register event source once (requires admin)
New-EventLog -LogName Application -Source 'WidgetAutomation' -ErrorAction SilentlyContinue

function Write-AutomationEvent {
    param(
        [string]$Message,
        [ValidateSet('Information','Warning','Error')]
        [string]$EntryType = 'Information',
        [int]$EventId = 1000
    )
    Write-EventLog -LogName Application `
                   -Source 'WidgetAutomation' `
                   -EntryType $EntryType `
                   -EventId $EventId `
                   -Message $Message
}
```
```powershell
function Write-StructuredLog {
    param(
        [string]$Level,
        [string]$Message,
        [hashtable]$Properties = @{}
    )

    $entry = [ordered]@{
        timestamp   = (Get-Date -Format 'o')   # ISO 8601
        level       = $Level.ToUpper()
        message     = $Message
        host        = $env:COMPUTERNAME
        pid         = $PID
        script      = $PSCommandPath
    } + $Properties

    $entry | ConvertTo-Json -Compress | Tee-Object -FilePath $LogPath -Append
}

# Usage
Write-StructuredLog -Level 'INFO' -Message 'Widget deployed' -Properties @{
    widget = 'widget-42'
    duration_ms = 342
}
```
```powershell
Import-Module PSFramework

Set-PSFLoggingProvider -Name logfile -Enabled $true `
    -FilePath 'C:\Logs\widget-%Date%.log'

Write-PSFMessage -Level Important -Message "Widget $Name deployed successfully"
Write-PSFMessage -Level Warning   -Message "Widget $Name in degraded state" -Tag 'health'
Write-PSFMessage -Level Error     -Message "Widget deployment failed" -ErrorRecord $_
```
```powershell
function Get-Widget {
    <#
    .SYNOPSIS
        Retrieves one or more widget objects from the widget service.

    .DESCRIPTION
        Get-Widget queries the widget service API and returns widget objects
        matching the specified criteria. Supports pipeline input and wildcards.

    .PARAMETER Name
        The name of the widget to retrieve. Accepts wildcards.

    .PARAMETER State
        Filter widgets by operational state. Valid values: Active, Inactive, Maintenance.

    .EXAMPLE
        Get-Widget -Name 'widget-*'
        Returns all widgets whose name starts with 'widget-'.

    .EXAMPLE
        Get-Widget -State Inactive | Remove-Widget
        Retrieves all inactive widgets and pipes them to removal.

    .INPUTS
        System.String. You can pipe widget names to Get-Widget.

    .OUTPUTS
        PSCustomObject. Returns widget objects with Name, State, and Priority properties.

    .NOTES
        Author:  Platform Automation Team
        Version: 1.2.0
        Requires API key in environment variable WIDGET_API_KEY.
    #>
    [CmdletBinding()]
    param (
        [Parameter(ValueFromPipeline)]
        [string]$Name = '*',

        [ValidateSet('Active','Inactive','Maintenance')]
        [string]$State
    )
    process { <# implementation #> }
}
```
```powershell
# Tests/Get-Widget.Tests.ps1
BeforeAll {
    Import-Module "$PSScriptRoot/../MyModule.psd1" -Force
}

Describe 'Get-Widget' {
    Context 'When the API returns results' {
        BeforeEach {
            Mock Invoke-RestMethod {
                return [PSCustomObject]@{ Name = 'widget-01'; State = 'Active'; Priority = 5 }
            } -ModuleName MyModule
        }

        It 'Returns a widget object with expected properties' {
            $result = Get-Widget -Name 'widget-01'
            $result.Name     | Should -Be 'widget-01'
            $result.State    | Should -Be 'Active'
        }

        It 'Calls the API with the correct URI' {
            Get-Widget -Name 'widget-01'
            Should -Invoke Invoke-RestMethod -Times 1 -ModuleName MyModule `
                   -ParameterFilter { $Uri -like '*widget-01*' }
        }
    }

    Context 'When the API is unreachable' {
        BeforeEach {
            Mock Invoke-RestMethod { throw 'Connection refused' } -ModuleName MyModule
        }

        It 'Throws a terminating error' {
            { Get-Widget -Name 'widget-01' } | Should -Throw
        }
    }
}
```
```powershell
# Run all tests with detailed output
Invoke-Pester -Path ./Tests -Output Detailed

# Code coverage and NUnit XML results (Pester 6 — use a configuration object;
# the v4-style -CodeCoverage/-OutputFile parameters are not in Pester 6)
$config = New-PesterConfiguration
$config.Run.Path                = './Tests'
$config.CodeCoverage.Enabled    = $true
$config.CodeCoverage.Path       = './Public'
$config.CodeCoverage.OutputPath = 'coverage.xml'
$config.TestResult.Enabled      = $true
$config.TestResult.OutputFormat = 'NUnitXml'
$config.TestResult.OutputPath   = 'test-results.xml'
Invoke-Pester -Configuration $config
```

---

```d2
direction: down

network_controls: "Network Controls" {shape: rectangle}
os_hardening: "OS Hardening" {shape: rectangle}
application_security: "Application Security" {shape: rectangle}
audit_monitoring: "Audit & Monitoring" {shape: rectangle}

network_controls -> os_hardening: hardens
os_hardening -> application_security: hardens
application_security -> audit_monitoring: hardens
```

## See also

- [Powershell — Deploy](../../deploy/)
