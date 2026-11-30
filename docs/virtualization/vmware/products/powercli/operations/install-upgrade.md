---
tags:
  - operations
  - powercli
  - vmware
description: "How to update VCF PowerCLI, move from VMware.PowerCLI and test scripts."
---
# PowerCLI — Lifecycle

<div class="kb-summary">
How to update VCF PowerCLI, move from VMware.PowerCLI and test scripts.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

record_the_current_versions: "Record the current versions" {shape: rectangle}
test_in_a_separate_environment: "Test in a separate environment" {shape: rectangle}
close_powershell_sessions: "Close PowerShell sessions" {shape: rectangle}
install_or_update: "Install or update" {shape: rectangle}
test_scripts: "Test scripts" {shape: rectangle}

record_the_current_versions -> test_in_a_separate_environment
test_in_a_separate_environment -> close_powershell_sessions
close_powershell_sessions -> install_or_update
install_or_update -> test_scripts
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

Updating PowerCLI **doesn't update vCenter or ESX**, and doesn't put hosts in maintenance
mode.

## Check Installed Version

```powershell
$PSVersionTable.PSVersion
Get-Module -ListAvailable -Name VMware*, VCF* | Select-Object Name, Version, Path
```

Save this list, and test your scripts with the new version on a **separate computer** first.

## Move from VMware.PowerCLI

`VCF.PowerCLI` replaces `VMware.PowerCLI`. Broadcom recommends a clean install:

1. Change `VMware.PowerCLI` imports to `VCF.PowerCLI` in a test copy of your scripts.
2. [Remove the old modules](#uninstall-old-modules) on a test computer.
3. [Install VCF.PowerCLI](../deploy/index.md#install-from-powershell-gallery).
4. Test every script with read-only commands, then repeat the steps on your other computers.

Some commands have moved to other modules, so scripts that load individual modules may need
changes. See the [install guide](https://developer.broadcom.com/powercli/installation-guide).

## Update VCF PowerCLI

If you installed it **online**, run:

```powershell
Update-Module -Name VCF.PowerCLI -Scope CurrentUser
```

Use the same scope as your installation. For an offline install, use a
[new ZIP](../deploy/index.md#offline-install). You can install modules separately, but test
which other modules they need. See [updates](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/installing-vmware-vsphere-powercli/update-powercli.html).

## Compatibility

Check the [compatibility matrix](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-powercli-compatibility-matrix.html) and
Broadcom's interoperability tool for each product. A successful connection **doesn't prove
that every command is supported**.

## Uninstall Old Modules

Find out which scripts and users need each module, and close **every** PowerShell session
that uses PowerCLI. List the folders first:

```powershell
Get-Module -ListAvailable VMware* | Select-Object -Property Name, Version, Path
```

Broadcom's steps delete the module folders whose names start with `VMware`. Check **each
exact folder** first, because other tools might use a module there. Don't use a loop that
removes everything and hides errors. See [uninstalling](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/installing-vmware-vsphere-powercli/uninstall-powercli.html).

## Verify

- Only the versions you want are listed, and they're in the right folders
- The certificate setting is still `Fail`
- Read-only scripts work with each vCenter version you support

---

## See also

- [PowerCLI — Health Checks](../health-checks/)
- [PowerCLI — Common Issues](../../troubleshooting/common-issues/)
- [PowerCLI — Procedures](../procedures/)
