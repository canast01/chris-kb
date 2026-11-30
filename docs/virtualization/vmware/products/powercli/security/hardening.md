---
tags:
  - powercli
  - security
  - vmware
description: "How to protect PowerCLI computers, scripts, accounts and connections."
---
# PowerCLI — Hardening

<div class="kb-summary">
How to protect PowerCLI computers, scripts, accounts and connections.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

trusted_computer: "Trusted computer" {shape: rectangle}
tested_script: "Tested script" {shape: rectangle}
limited_account: "Limited account" {shape: rectangle}
valid_certificate: "Valid certificate" {shape: rectangle}
reviewed_logs: "Reviewed logs" {shape: rectangle}

trusted_computer -> tested_script
tested_script -> limited_account
limited_account -> valid_certificate
valid_certificate -> reviewed_logs
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

## PowerCLI Configuration Hardening

```powershell
Get-PowerCLIConfiguration
Set-PowerCLIConfiguration -Scope User -InvalidCertificateAction Fail
Set-PowerCLIConfiguration -Scope User -DefaultVIServerMode Single
```

`Single` mode reduces mistakes, but **still use `-Server`** in scripts. Scripts can override
these settings for one session, so check them too. See
[setting scopes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/configuring-vmware-vsphere-powercli/configuring-vsphere-powercli-for-different-users-and-user-groups.html).

## PowerShell Execution Policy

On Windows, follow your company's policy. An execution policy helps prevent accidents, but
**it isn't a security boundary**. Don't change it for the whole computer just to run one
script.

## Script Signing

Use your company's code-signing process. Choose the certificate by its **approved
thumbprint**, not the first one listed. A signature shows who signed a script and whether
it's changed, not that it's safe.

## Audit Log Review

```powershell
$events = @(Get-VIEvent -Start (Get-Date).AddDays(-1) -MaxSamples 1000 -Server $conn -ErrorAction Stop)
$events.Count
$events | Select-Object CreatedTime, UserName, FullFormattedMessage
```

If the count reaches the limit, **some events may be missing**. vCenter might not keep
events for long either, so send its logs to a separate system.

## Hardening Checklist

- [ ] Certificate checks use `Fail` in every scope, and no script overrides them
- [ ] There are no passwords, tokens or session IDs in commands, code or logs
- [ ] No passwords are saved with `Export-Clixml` on macOS or Linux
- [ ] Each job has its own account, and its access has been tested
- [ ] Changes check for **exactly one** object and the right vCenter
- [ ] Scripts don't turn off confirmations by default, or hide errors
- [ ] Jobs close their own connections, even if they fail
- [ ] Modules come from the approved source, and the version is recorded

---

## See also

- [PowerCLI — Access Control](../access-control/)
- [PowerCLI — Authentication](../authentication/)
- [PowerCLI — Health Checks](../../operations/health-checks/)
