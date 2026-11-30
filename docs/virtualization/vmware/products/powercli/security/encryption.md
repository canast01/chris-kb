---
tags:
  - powercli
  - security
  - vmware
description: "How to check vSAN and VM encryption settings, and plan key changes safely."
---
# PowerCLI — Encryption

<div class="kb-summary">
How to check vSAN and VM encryption settings, and plan key changes safely.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

back_up_and_check_health: "Back up and check health" {shape: rectangle}
check_the_key_provider: "Check the key provider" {shape: rectangle}
test_the_change: "Test the change" {shape: rectangle}
get_approval: "Get approval" {shape: rectangle}
watch_until_it_finishes: "Watch until it finishes" {shape: rectangle}

back_up_and_check_health -> check_the_key_provider
check_the_key_provider -> test_the_change
test_the_change -> get_approval
get_approval -> watch_until_it_finishes
```

## Before you begin

- **Version:** these steps were checked against the **VCF PowerCLI 9.1** guide, and the
  command help for module version 13.5.2
- **Access:** use your own account, with only the access you need
- **vCenter:** commands without `-Server` can run on **every vCenter you're connected to**
- **Changes:** get approval, and use `-WhatIf` first if the command supports it
- **Testing:** unless the page says otherwise, these steps **weren't run on a real vCenter**

!!! danger "Don't use the old encryption commands"
    Several **don't exist**. Losing access to your encryption keys can mean **losing access
    to your data**. Before any change, check your backups and key provider recovery plan.

## vSAN Encryption

These commands only read settings. `$conn` is one vCenter connection:

```powershell
$cluster = @(Get-Cluster -Name 'Production' -Server $conn | Where-Object Name -eq 'Production')
if ($cluster.Count -ne 1) { throw "Found $($cluster.Count) clusters" }
Get-VsanClusterConfiguration -Cluster $cluster[0] -Server $conn | Format-List *
Get-Help Start-VsanEncryptionConfiguration -Full
```

`Start-VsanEncryptionConfiguration` turns encryption on or off, and changes keys. Follow
the vSAN guide for your version. Check these options carefully:

| Option | What it does |
|---|---|
| `-ShallowRekey` | Changes the key encryption key and rewraps the data keys |
| `-DeepRekey` | **Re-encrypts every disk.** It can take a long time |
| `-EraseDisksBeforeUse` | **Erases disks** as part of the change |
| `-AllowReducedRedundancy` | Can move less data, so there may be **less protection** during the change |

Check vSAN health and free space first. Don't start while data is resyncing or any host
has a problem.

## VM Encryption

Check the VM's disks, snapshots, power state, storage policies and key provider. Changing a
VM to a non-encrypted policy can **decrypt it**. Use the vSphere guide for your version,
test on a VM you can lose, and back up the real one first.

## Key Providers

```powershell
Get-KeyManagementServer -Server $conn
Get-Help Add-KeyManagementServer -Full
```

Use `-Credential` instead of putting a password in the command. Check the server's
certificate with its owner before you use `-TrustKeyManagementServer`. Before you change or
remove a provider, find out **what's still using its keys**.

## Saved Passwords

`Export-Clixml` **doesn't encrypt passwords on macOS or Linux**. Don't keep an encrypted
password in the same place as its key. See
[saved passwords](authentication.md#saved-passwords).

## TLS and Certificate Settings

Use `Fail`, and check the CA's fingerprint before you trust it. See
[certificate checks](authentication.md#certificate-validation).

---

## See also

- [PowerCLI — Hardening](../hardening/)
- [PowerCLI — Health Checks](../../operations/health-checks/)
