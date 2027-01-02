---
tags:
  - security
  - vmware
  - vsan
  - vsphere-8
description: "vSAN encryption for data on disk and on the network: what each one needs, how to switch it on, and what happens without the key."
---
# vSAN — Encryption

<div class="kb-summary">
Encrypt the data on the disks, on the network, or both. What you need first, and what can go wrong.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
k: "Key provider"
a: "Host A:\ndisks encrypted"
b: "Host B:\ndisks encrypted"
k -> a: "key"
k -> b: "key"
a <-> b: "encrypted traffic,\nhosts make the keys"
```
## Before you begin

- **Access:** the *Administrator* role
- **Way back:** save the current settings, and keep a second way to sign in
- **Test:** try it on one test system first, and get approval for the real one

## Two Kinds

| | On disk (*at rest*) | On the network (*in transit*) |
|---|---|---|
| Protects when | a disk is stolen or sold | someone listens |
| Needs a key provider | **yes** | no |
| Rewrites all data | **yes** | no |
| New keys | you decide | by itself, every day by default |

You can use one, or both. Machines keep running, and notice nothing.

## Choose the Key Provider

- **Native Key Provider:** part of vCenter, and the hosts keep the key. Good for most
- **Your own key server (KMS):** when a rule asks for it. Hosts and vCenter must reach it on TCP 5696

!!! danger "The key server must not be on the vSAN that it protects"
    After a power failure, the hosts need the key to open the disks. If the key is on those disks, **nothing starts**. The same goes for the only copy of the key backup.

With a KMS, use at least two servers. Hosts with a TPM can [keep the keys over a restart](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/virtual-machine-encryption/key-peristence-overview.html).

## Switch On: Data on Disk

**Best on a new, empty cluster.** On a full one, vSAN rewrites every disk, one after another. That can take hours or days, and makes it slower.

1. Back up the key provider, and the machines
2. Check vSAN health: no errors, and nothing is resyncing
3. Check the free space. Keep at least 30% free
4. **Cluster → Configure → vSAN → Services → Data Services → Edit**
5. Switch on *Data-At-Rest Encryption*, and choose the key provider
6. Leave *Allow reduced redundancy* **off**. With it, a failed disk during the work can cost you data
7. Wait until the task and all resyncing are finished

| Version | On a cluster with data |
|---|---|
| vSAN OSA | on and off |
| vSAN ESA 8.0, 8.0 U1 | no. Only when you create it |
| vSAN ESA 8.0 U2 | on, but not off |
| vSAN ESA 8.0 U3 and later | on and off |

Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/understanding-vsphere-hardening-and-compliance/understanding-vsphere-security-configuration-guide/vsan-security-controls-reference.html).

## Switch On: Network

The same place, *Data-In-Transit Encryption*. No data is rewritten. PowerCLI has no option for it.

## Key Rotation

| | Shallow rekey | Deep rekey |
|---|---|---|
| Changes | the key that protects the other keys | all keys |
| Rewrites all data | no | **yes** |
| Use it | as often as your rules say | only if keys may have been stolen |

**Before either one:** no errors, nothing resyncing, the key provider works, and it's backed up. **Keep the old keys.** Never run both together. If it stops halfway, call Broadcom support, and don't repeat it.

## When the Key Provider Is Down

- **Running hosts** go on working
- **A host that restarts** can't open its disks, unless it kept the key
- **So:** don't restart hosts until the key provider is back

## Old Disks

!!! danger "Taking a disk out doesn't prove that it's erased"
    An older version of this page said so, without a source. Use your security team's way of destroying disks, and get proof for each one.

## Verify

```powershell
# Only reading. This shows only the encryption on disk
Get-VsanClusterConfiguration -Cluster '<cluster>' | Select-Object Cluster, EncryptionEnabled, KeyProvider
```

For both kinds, look in the vSphere Client: **Cluster → Monitor → vSAN → Skyline Health**. All checks for encryption should be green.

## See also

- [vSAN — Hardening](hardening.md)
- [vCenter — Encryption](../../vcenter/security/encryption.md)
- [ESXi — Encryption](../../esxi/security/encryption.md)
