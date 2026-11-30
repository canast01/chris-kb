---
tags:
  - powercli
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to fix common PowerCLI problems without turning off safety checks."
---
# PowerCLI — Common Issues

<div class="kb-summary">
How to fix common PowerCLI problems without turning off safety checks.

*Applies to: VCF PowerCLI 9.1*
</div>
![PowerCLI — Common Issues](../../../../../assets/virtualization-vmware-powercli-troubleshooting-common-issues.svg)

```d2
direction: down

save_the_exact_error: "Save the exact error" {shape: rectangle}
check_the_connection: "Check the connection" {shape: rectangle}
check_access_and_versions: "Check access and versions" {shape: rectangle}
test_a_read_only_command: "Test a read-only command" {shape: rectangle}
fix_the_cause: "Fix the cause" {shape: rectangle}

save_the_exact_error -> check_the_connection
check_the_connection -> check_access_and_versions
check_access_and_versions -> test_a_read_only_command
test_a_read_only_command -> fix_the_cause
```

## Diagnostic Flow

Save the full error, and check whether **anything changed** before you try again. Don't hide
errors, or treat no results as success.

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

## Certificate Error on Connect

Check the name, dates and trusted CA. **Don't use `Ignore`, and don't trust a certificate
just because the server sent it.** See
[certificate checks](../security/authentication.md#certificate-validation).

## Module Not Found

```powershell
$PSVersionTable.PSVersion
Get-Module -ListAvailable -Name VMware*, VCF* | Select-Object Name, Version, Path
$env:PSModulePath -split [IO.Path]::PathSeparator
```

Make sure it's installed for this user and this version of PowerShell. Use the
[install steps](../deploy/index.md#install-from-powershell-gallery), and don't skip
publisher checks.

## Connection Refused / Timeout

Check DNS, the firewall, proxy, vCenter services and certificate. Don't disconnect other
people's sessions, or force an old TLS version.

## Session Expired / Invalid Session

Find out which connection failed. Before you run a change again, **check whether the first
attempt worked**. Reconnect, get the objects again, then decide what to do. Don't increase
session time limits as a quick fix.

## Long-running commands time out

The default web timeout is **300 seconds**. A timeout doesn't prove that the task stopped, so
check it in vCenter. Don't start it again until you know. See
[timeout settings](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/configuring-vmware-vsphere-powercli/modify-the-timeout-settings-for-long-running-commands.html).

## Cmdlet or Parameter Not Found

```powershell
Get-Command -Name Get-VM | Select-Object Name, Source, Version
Get-Help Get-VM -Full
```

The command may have moved, changed or never existed. Check the help for **your** module
version. Don't replace it with one that has a similar name.

## Multiple Module Versions Conflict

Save the module list and test on another computer. Use the
[update steps](../operations/install-upgrade.md#uninstall-old-modules). Don't remove every
older version in a loop.

## Get-VM Returns Empty on Known VMs

```powershell
$conn | Select-Object Name, User, IsConnected
Get-VM -Server $conn -ErrorAction Stop | Select-Object Name, Id
```

Check the vCenter, your account's access and any filters. An account might be able to see
only **some** VMs.

## vSAN Commands Unavailable

`Get-VsanClusterHealthSummary` **doesn't exist**. Check for the correct command:

```powershell
Get-Command -Name Test-VsanClusterHealth | Select-Object Name, Source, Version
```

## Verify resolution

- The original read-only test works on the right vCenter
- Any earlier change has been checked, and not repeated by mistake
- Certificate checks are still on, and temporary access has been removed

---

## See also

- [PowerCLI — Diagnostics](../diagnostics/)
- [PowerCLI — Escalation](../escalation/)
- [PowerCLI — Health Checks](../../operations/health-checks/)
