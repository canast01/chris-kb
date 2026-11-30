---
tags:
  - powercli
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to collect PowerCLI versions, errors and test results safely."
---
# PowerCLI — Diagnostics

<div class="kb-summary">
How to collect PowerCLI versions, errors and test results safely.

*Applies to: VCF PowerCLI 9.1*
</div>
![PowerCLI — Diagnostics](../../../../../assets/virtualization-vmware-powercli-troubleshooting-diagnostics.svg)

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

- **Privacy:** errors and logs can contain names, commands and tokens. Check them before
  you share them, and don't run the failing change again just to collect logs

## Step 1 — Check versions and connection state

```powershell
$PSVersionTable | Select-Object PSVersion, PSEdition, OS
Get-Module -ListAvailable -Name VMware*, VCF* | Select-Object Name, Version, Path
Get-PowerCLIConfiguration
$conn | Select-Object Name, Version, Build, IsConnected
```

## Step 2 — Read the full exception

Do this before you run anything else:

```powershell
$Error[0] | Format-List * -Force
$Error[0].Exception | Format-List * -Force
$Error[0].ScriptStackTrace
```

## Step 3 — Test one read-only command

Use a harmless command with one connection and a test object:

```powershell
try {
    Get-VM -Name 'test-vm' -Server $conn -ErrorAction Stop | Select-Object Name, Id, PowerState
}
catch { $_ | Format-List * -Force }
```

Don't turn on debug logging while handling passwords or tokens. If Broadcom Support asks for
it, use a test system, a short time limit and a protected folder.

## Step 4 — Use ExtensionData safely

`ExtensionData` and `Get-View` can **change systems if you call their methods**. Only read
their properties:

```powershell
$vm = @(Get-VM -Name 'test-vm' -Server $conn -ErrorAction Stop | Where-Object Name -eq 'test-vm')
if ($vm.Count -ne 1) { throw "Found $($vm.Count) VMs" }
$vm[0].ExtensionData.Runtime | Select-Object PowerState, ConnectionState, ConsolidationNeeded
```

Don't reload or refresh a VM as a diagnostic step.

## Step 5 — Check slow reports

Run the report against **one small folder or cluster** first. Use `Measure-Command` to time
it, but remember that this **runs the command**. Compare the results as well as the time.
See [Get-View](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/using-get-view.html).

## Step 6 — Test vCenter connectivity

Use the [network test](../architecture/ports.md#verify), then make a normal connection with
certificate checks on. Don't use `-SkipCertificateCheck`.

## Step 7 — Collect data for support

Record the exact versions, time, error and steps. See
[Escalation](escalation.md#collect-support-data) before you create a support bundle.

## Verify resolution

- The same **safe test** now works
- You've turned off debug logging, and deleted or protected any files
- You've checked the final state in vCenter

---

## See also

- [PowerCLI — Common Issues](../common-issues/)
- [PowerCLI — Escalation](../escalation/)
