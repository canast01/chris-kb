---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "What is encrypted on ESXi and how to check it: virtual machines, vMotion, Secure Boot, TPM and the certificates of the hosts."
---
# ESXi Encryption

<div class="kb-summary">
What is encrypted, how to check it, and what to do with the keys and certificates.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
k: "Key provider,\nset up in vCenter"
h: "ESXi host\nwith TPM"
v: "Encrypted\nmachine"
s: "vSAN data\non disk"
k -> h: "key"
h -> v
h -> s
```
## Before you begin

- **Access:** the *Administrator* role
- **Way back:** save the current settings, and keep a second way to sign in
- **Test:** try it on one test system first, and get approval for the real one

## At a Glance

| What | Protects against | Needs a key provider |
|---|---|---|
| Encrypted machine | someone copies the disk files | yes |
| [vSAN encryption](../../vsan/security/encryption.md) | a disk is stolen or sold | yes |
| Encrypted vMotion | someone listens on the network | no |
| Secure Boot | changed ESXi software | no |
| TPM | a changed start of the host | no |

!!! danger "No key, no data"
    Back up the key provider **before** you encrypt anything. Keep the file and its password in two different places, outside this platform. See [vCenter encryption](../../vcenter/security/encryption.md).

## Encrypted Machines

Shut the machine down first. Then right-click it: **VM Policies → Edit VM Storage Policies → VM Encryption Policy**. You need free space for a second copy of the disks.

Which ones are encrypted?

```powershell
# Only reading
Get-VM | Where-Object { $_.ExtensionData.Config.KeyId } | Select-Object Name
```

An encrypted machine can **only** be started where its key is. Check that your backup software supports it, and test a restore.

## Encrypted vMotion

| Setting | Meaning |
|---|---|
| Opportunistic | encrypted if both hosts can. **This is the default, and fine for most** |
| Required | otherwise it doesn't move |
| Disabled | never encrypted |

Encrypted machines **always** move encrypted. To change it: **Edit Settings → VM Options → Encryption**.

## Secure Boot

The host only starts with software that is signed. You switch it on in the **server's firmware** (UEFI). It **doesn't need a TPM**.

**Check first** if the host is ready, in an SSH session. Otherwise it may not start any more:

```bash
# Can Secure Boot be switched on? Only reading
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
# Is it on now? Only reading
/usr/lib/vmware/secureboot/bin/secureBoot.py -s
```

Then put the host in maintenance mode, and change it in the firmware. One host at a time.

## TPM

A chip in the server that measures how the host starts. vCenter compares it with what it should be. To see the result, select the **data center → Monitor → Security**.

```powershell
# "accepted" is good. Empty means: no TPM 2.0, or it isn't switched on
Get-VMHost | Select-Object Name, @{N='TPM'; E={$_.ExtensionData.Summary.TpmAttestation.Status}}
```

**Save the recovery key** of each host with a TPM. You need it after a new system board: [ESXi Hardening](hardening.md).

## Certificates of the Hosts

| Mode | Who signs | Use it |
|---|---|---|
| `vmca` | vCenter. This is the default | nearly always |
| `custom` | your own CA | when a rule demands it |
| `thumbprint` | nobody | only to look for errors |

- vCenter warns you **240 days** before the end, and again at 30 days
- To renew: **host → Configure → System → Certificate → Renew**. The host must be connected, and **not** in maintenance mode
- A host certificate can't last longer than vCenter's own root certificate

How long are they still good?

```powershell
# Only reading
Get-VMHost | ForEach-Object {
    $c = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new([byte[]]$_.ExtensionData.Config.Certificate)
    [PSCustomObject]@{ Host = $_.Name; Ends = $c.NotAfter; Days = ($c.NotAfter - (Get-Date)).Days }
} | Sort-Object Days
```

Sources: [Renew certificates](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/certificate-management-for-esxi-hosts/renew-esxi-certificates.html), [Secure Boot](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/uefi-secure-boot-for-esxi-hosts.html).

!!! warning "Two old checks on this page showed nonsense"
    The old PowerCLI checks for Secure Boot and TPM read the wrong fields. If you reported results from them, check again with the commands above.

## Verify

- [ ] The key backup was **restored once** as a test
- [ ] Secure Boot is on, on every host
- [ ] TPM shows *accepted*, or you know why not
- [ ] No certificate ends within 60 days

## See also

- [ESXi — Hardening](hardening.md)
- [vCenter — Encryption](../../vcenter/security/encryption.md)
- [vSAN — Encryption](../../vsan/security/encryption.md)
