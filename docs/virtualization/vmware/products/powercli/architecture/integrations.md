---
tags:
  - architecture
  - powercli
  - vmware
description: "How to find the right PowerCLI commands for NSX, vSAN, Site Recovery and more."
---
# PowerCLI — Integrations

<div class="kb-summary">
How to find the right PowerCLI commands for NSX, vSAN, Site Recovery and more.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

check_product_compatibility: "Check product compatibility" {shape: rectangle}
find_the_supported_command: "Find the supported command" {shape: rectangle}
read_its_help: "Read its help" {shape: rectangle}
use_a_limited_account: "Use a limited account" {shape: rectangle}
test_read_only_commands: "Test read-only commands" {shape: rectangle}

check_product_compatibility -> find_the_supported_command
find_the_supported_command -> read_its_help
read_its_help -> use_a_limited_account
use_a_limited_account -> test_read_only_commands
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

!!! warning "Old commands removed"
    The old NSX segment and transport node commands, and the SRM plan and failover commands,
    **aren't in the official modules we checked**. Don't use them.

Broadcom shows some passwords in commands. **Don't copy that.** Use a supported credential
prompt or your vault, and keep certificate checks on.

## NSX Integration

The NSX Policy SDK uses `Connect-NsxServer`. Use `Get-NsxOperation` to find the command for
an API method and path, then read its help:

```powershell
Get-Help Connect-NsxServer -Full
Get-Help Get-NsxOperation -Full
```

See [NSX SDK navigation](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-the-nsx-policy-api-with-vmware-powercli/navigate-the-nsx-policy-sdk-for-powershell.html).

## vSAN Integration

vSAN commands use your vCenter connection. Use `Test-VsanClusterHealth`, as shown in
[Health Checks](../operations/health-checks.md#individual-checks).

## VMware Live Site Recovery (formerly SRM)

The newer SDK uses `Connect-SrmSdkServer` and `Invoke-Srm...` commands. These only help you
find commands and don't start a recovery:

```powershell
Get-Command -Module VMware.Sdk.Srm
Get-SrmOperation -Method GET -Path '/pairings/{pairing_id}/protection-management/groups'
```

A recovery can **shut down apps and change replication**. Don't run one from a copied
script. Use an approved recovery plan. Even a test needs its network, storage and cleanup
steps checked. See
[the SDK guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-the-srm-api-with-vmware-powercli/navigating-the-site-recovery-manager-sdk-for-powershell.html).

## HCX Migration Integration

Read the help for your HCX module, and check the migration type, network and rollback plan:

```powershell
Get-Help Connect-HCXServer -Full
Get-Help Get-HCXMigration -Full
```

## VCF Operations (formerly Aria Operations)

Use `Connect-OMServer` from `VMware.VimAutomation.vROps`. Don't send a password using
`-SkipCertificateCheck`. See
[connecting to VCF Operations](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vrealize-operations-with-powercli/connect-to-a-vrealize-operations-server.html).

## CI/CD Pipeline Integration

- Don't give **every code change** access to real vCenter passwords
- Use protected branches, approvals and a runner that only trusted people can use
- Use a read-only account for checks, and a separate account for approved changes
- Always [close the connection](../security/authentication.md#scheduled-jobs-and-pipelines)

---

## See also

- [PowerCLI — How It Works](../how-it-works/)
- [PowerCLI — Deploy](../../deploy/)
