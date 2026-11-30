---
tags:
  - powercli
  - security
  - vmware
description: "How to sign in to vCenter safely and protect saved passwords."
---
# PowerCLI — Authentication

<div class="kb-summary">
How to sign in to vCenter safely and protect saved passwords.

*Applies to: VCF PowerCLI 9.1*
</div>
![PowerCLI — Authentication](../../../../../assets/virtualization-vmware-powercli-security-authentication.svg)

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

## Sign in

Let PowerCLI ask for your password. `-NotDefault` stops other commands from using this
connection by accident, so add `-Server $conn` to each one:

```powershell
$conn = Connect-VIServer -Server vc.example.com -NotDefault -ErrorAction Stop
$conn | Select-Object Name, User, Version, IsConnected
```

Don't put a password in a command, script or ticket. Don't use `Connect-VIServer -Force`,
because it **hides prompts, including certificate warnings**. If vCenter uses an outside
sign-in provider, see [external identity providers](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/connecting-to-a-vcenter-server-system/connect-to-a-vcenter-server-system-configured-for-an-external-identity-provider.html).

## Saved passwords

!!! danger "Export-Clixml only encrypts passwords on Windows"
    On **macOS and Linux, the password is saved as plain text**. Don't save one this way
    there. If you already have, **change the password**, then delete the file and any
    copies. See [Microsoft's guide](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/export-clixml?view=powershell-7.5).

On Windows, only the **same user on the same computer** can normally open the file. Anyone
who can run code as that user can use the password, so a vault is safer. Never keep an
encrypted password and its key together.

## Scheduled jobs and pipelines

- Use a separate account with only the access the job needs
- Load its password from your vault while the job runs. Don't show it in logs
- Only let trusted code and people use the runner and its passwords
- Always close the job's connection, **even if a step fails**

```powershell
$ErrorActionPreference = 'Stop'
$conn = $null
try {
    # $credential comes from your vault
    $conn = Connect-VIServer -Server vc.example.com -Credential $credential -NotDefault
    Get-VMHost -Server $conn
}
finally {
    if ($conn) { Disconnect-VIServer -Server $conn -Confirm:$false }
}
```

Don't reuse session IDs. `-Session` is **deprecated**, and a stolen ID could let someone
use your session.

## Certificate Validation

| Setting | What happens if the certificate isn't valid |
|---|---|
| `Unset` (default) | The same as `Fail` |
| `Fail` | **Doesn't connect.** Use this in production |
| `Prompt` | Asks what to do |
| `Warn` | Shows a warning, but **still connects** |
| `Ignore` | **Connects without checking.** Don't use it with real passwords |

On **Linux and macOS, only `Fail` and `Ignore` are available**. See
[Broadcom's guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/configuring-vmware-vsphere-powercli/configuring-powercli-invalid-server-certificate-actions/configure-invalid-server-certificate-action.html).

```powershell
Get-PowerCLIConfiguration
Set-PowerCLIConfiguration -Scope User -InvalidCertificateAction Fail
```

Check **every scope** in the first command. A session setting can be different from your
saved one. To fix an untrusted certificate, get the CA certificate from your certificate
team and **compare its fingerprint another way** before you trust it. Never trust whatever
certificate the server sends without checking it.

## Multi-vCenter Sessions

Keep each connection in its own variable, and use `-Server` every time:

```powershell
$vc1 = Connect-VIServer -Server vc1.example.com -NotDefault -ErrorAction Stop
$vc2 = Connect-VIServer -Server vc2.example.com -NotDefault -ErrorAction Stop
Get-VM -Server $vc1

Disconnect-VIServer -Server $vc1
Disconnect-VIServer -Server $vc2
```

Don't use `Disconnect-VIServer *` in a shared session, because it closes **every**
connection. See [default connections](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-vsphere-powercli-specific-concepts/managing-default-server-connections-with-powercli.html).

---

## See also

- [PowerCLI — Access Control](../access-control/)
- [PowerCLI — Hardening](../hardening/)
