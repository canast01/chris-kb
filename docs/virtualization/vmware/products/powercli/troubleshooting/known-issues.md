---
tags:
  - troubleshooting
  - powercli
  - vmware
  - known-issues
description: "PowerCLI symptoms to check, with links to official version information."
---
# VMware PowerCLI — Known Issues and Error Codes

<div class="kb-summary">
PowerCLI symptoms to check, with links to official version information.

*Applies to: VCF PowerCLI 9.1*
</div>
![VMware PowerCLI — Known Issues and Error Codes](../../../../../assets/virtualization-vmware-powercli-troubleshooting-known-issues.svg)

```d2
direction: down

record_the_exact_error: "Record the exact error" {shape: rectangle}
check_your_versions: "Check your versions" {shape: rectangle}
read_the_official_notes: "Read the official notes" {shape: rectangle}
test_safely: "Test safely" {shape: rectangle}
fix_or_escalate: "Fix or escalate" {shape: rectangle}

record_the_exact_error -> check_your_versions
check_your_versions -> read_the_official_notes
read_the_official_notes -> test_safely
test_safely -> fix_or_escalate
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

These are symptoms to check, **not confirmed bugs**.

## Connection and Authentication

| Symptom | What to check |
|---|---|
| Certificate error | The name, dates and CA. Keep the setting on `Fail` |
| Connection error | DNS, firewall, proxy, services and compatibility |
| Not connected, or no data | Use `-ErrorAction Stop`, and check the connection, access and `-Server` |

## Module Loading

| Symptom | What to check |
|---|---|
| A module won't load | Your PowerShell version, module versions and folders |
| The install reports existing commands | Remove the old product first. `-AllowClobber` is only a workaround |
| Publisher error | Check the source and signature. **Don't skip the check just to clear it** |

## API and Cmdlet

| Symptom | What to check |
|---|---|
| A command or option isn't found | The help for your version. Some old commands never existed |
| A long task times out | The task in vCenter. It **may still be running** |
| NTP settings don't work | The servers with `Get-VMHostNtpServer`, the service policy and the host's time. Plan any service restart |

See the [compatibility matrix](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/vmware-powercli-compatibility-matrix.html) and
[installation troubleshooting](https://developer.broadcom.com/powercli/installation-guide).

---

## See also

- [PowerCLI — Common Issues](../common-issues/)
- [PowerCLI — Escalation](../escalation/)
