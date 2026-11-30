---
tags:
  - deployment
  - powercli
  - vmware
search:
  boost: 1.5
description: "How to install VCF PowerCLI and make a safe first connection."
---
# PowerCLI — Deploy

<div class="kb-summary">
How to install VCF PowerCLI and make a safe first connection.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

check_compatibility: "Check compatibility" {shape: rectangle}
install_powershell: "Install PowerShell 7" {shape: rectangle}
remove_old_modules: "Remove old modules" {shape: rectangle}
install_vcf_powercli: "Install VCF.PowerCLI" {shape: rectangle}
test_a_read_only_connection: "Test a read-only connection" {shape: rectangle}

check_compatibility -> install_powershell
install_powershell -> remove_old_modules
remove_old_modules -> install_vcf_powercli
install_vcf_powercli -> test_a_read_only_connection
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

## Prerequisites

- **PowerShell 7.0.13 or later** is required. Broadcom recommends **7.4 or later**
- Windows PowerShell 5.1 has been **deprecated** since VCF PowerCLI 9.0
- Windows, Linux and macOS are supported. Check the
  [compatibility matrix](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-powercli-compatibility-matrix.html) for your products
- Use a limited account and a trusted vCenter certificate

## Install from PowerShell Gallery

Broadcom recommends a **clean install**. If you have `VMware.PowerCLI`,
[remove it first](../operations/install-upgrade.md#uninstall-old-modules). Make sure you're
using the approved repository:

```powershell
Get-PSRepository
Install-Module -Name VCF.PowerCLI -Scope CurrentUser
Get-Module -Name VCF.PowerCLI -ListAvailable | Select-Object Name, Version, Path
```

Don't use `-Force`, `-AllowClobber` or `-SkipPublisherCheck` as standard options. Broadcom
lists the last two as **workarounds** for upgrades from older versions. Skipping the publisher
check removes a safety check, so find out why there's an error first.

## Offline Install

Download the ZIP from Broadcom's [install guide](https://developer.broadcom.com/powercli/installation-guide). Check it using your
company's process, then extract it to a folder listed in `$env:PSModulePath`. On Windows,
unblock **only the files you've checked**. Then run:

```powershell
Get-Module -Name VCF.PowerCLI -ListAvailable | Select-Object Name, Version, Path
```

`Update-Module` doesn't work for offline installs. Use a new ZIP for each update. See
[offline installation](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/installing-vmware-vsphere-powercli/install-powercli-offline.html).

## First Connection

```powershell
Set-PowerCLIConfiguration -Scope Session -InvalidCertificateAction Fail
$conn = Connect-VIServer -Server vc.example.com -NotDefault -ErrorAction Stop
$conn | Select-Object Name, User, Version, IsConnected
Get-VMHost -Server $conn -ErrorAction Stop | Select-Object Name, ConnectionState
Disconnect-VIServer -Server $conn
```

Enter your password when asked. If the certificate isn't trusted, **don't use `Ignore`**.
See [certificate checks](../security/authentication.md#certificate-validation).

## Service Account Setup

Start with a [real read-only role](../security/access-control.md#create-a-read-only-role).
Test what the account can **and can't** do.

## Proxy Configuration

Check with your network team first. This skips the proxy for PowerCLI connections in this
session:

```powershell
Get-PowerCLIConfiguration | Select-Object Scope, ProxyPolicy
Set-PowerCLIConfiguration -Scope Session -ProxyPolicy NoProxy
```

## Verify

- `VCF.PowerCLI` is the version you expect, and PowerShell is supported
- The connection is to the right vCenter, with a valid certificate
- A read-only command works, and the connection is closed afterwards

---

## See also

- [PowerCLI — How It Works](../architecture/how-it-works/)
- [PowerCLI — Health Checks](../operations/health-checks/)
- [PowerCLI — Common Issues](../troubleshooting/common-issues/)
