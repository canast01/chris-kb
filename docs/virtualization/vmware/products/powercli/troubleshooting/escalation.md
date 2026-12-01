---
tags:
  - powercli
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "What to collect and protect before you contact Broadcom Support."
---
# PowerCLI — Escalation

<div class="kb-summary">
What to collect and protect before you contact Broadcom Support.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

stop_unsafe_changes: "Stop unsafe changes" {shape: rectangle}
save_the_exact_error: "Save the exact error" {shape: rectangle}
create_a_safe_test: "Create a safe test" {shape: rectangle}
check_files_for_private_data: "Check files for private data" {shape: rectangle}
open_a_support_case: "Open a support case" {shape: rectangle}

stop_unsafe_changes -> save_the_exact_error
save_the_exact_error -> create_a_safe_test
create_a_safe_test -> check_files_for_private_data
check_files_for_private_data -> open_a_support_case
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

## When to Escalate

Contact Broadcom Support if a documented command fails in a supported setup, or a change may
have left vCenter in an **unsafe or unclear state**. Your agreement sets the severity levels,
response times and contact details. The old table, phone numbers and trace settings had no
confirmed source, so they were removed.

## Pre-Escalation Check

- [ ] You've stopped the script, and checked **what had already changed**
- [ ] You've saved the full error before running more commands
- [ ] You've checked compatibility, access, certificates and the command's help
- [ ] You've tried a safe, read-only test in a new PowerShell session

## Collect Support Data

Include the exact versions, vCenter build, time zone, full error and what you expected.
Remove passwords, tokens, session IDs, private names and customer data.

Broadcom's guide includes `Get-ErrorReport`, which creates a ZIP file from a script that
shows the problem.

!!! danger "Only use a harmless test script"
    We haven't confirmed whether `Get-ErrorReport` **runs** the script. Broadcom's example
    includes `Start-VM`. **Don't give it a script that can make changes.** Use a read-only
    test, and check the ZIP file before you send it.

Read its full help first, and follow
[Broadcom's support bundle steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/generate-a-powercli-support-bundle.html):

```powershell
Get-Help Get-ErrorReport -Full
```

## Write a Safe Test

Use the **smallest read-only script** that shows the problem, with fake names. Don't include
a password or turn off certificate checks:

```powershell
$conn = Connect-VIServer -Server vc.example.com -NotDefault -ErrorAction Stop
try { Get-VM -Name 'test-vm' -Server $conn -ErrorAction Stop }
finally { Disconnect-VIServer -Server $conn -Confirm:$false }
```

## What NOT to Do

- Don't repeat a failed delete, move or failover to create an example
- Don't change versions **during an incident** unless it's part of the agreed fix
- Don't remove every module, or skip certificate or publisher checks
- Don't send passwords, session IDs or unchecked logs

## Useful Details for Case Updates

Include what's changed, new errors, each exact test and its result. If you can't confirm
something, **say it's unknown**.

## Verify resolution

- Broadcom's fix works in a safe test, and then in the approved live system
- You've checked the state of every object the original script could have changed
- You've closed test connections, and protected or deleted the support files

---

## See also

- [PowerCLI — Diagnostics](../diagnostics/)
- [PowerCLI — Common Issues](../common-issues/)

---
