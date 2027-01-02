---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "vSphere security in plain words: VM encryption and keys, vTPM, Secure Boot, VBS, single sign-on with a second factor, and lockdown mode."
---
# vSphere Security

<div class="kb-summary">
Encryption, trusted start, sign-in and lockdown: what each one protects, and what can lock you out.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
k: "Key provider\nholds the main key"
h: "Host makes\na data key"
v: "Data of the machine\nis encrypted"
s: "Data key is saved\nnext to the data,\nlocked by the main key"
k -> h -> v
h -> s
```

## What Can Lock You Out

| You lose | Then |
|---|---|
| The **key** of an encrypted machine | The data is gone, for ever |
| The key provider | Encrypted machines, and those with a **vTPM**, don't start |
| The identity provider | Nobody signs in, except `administrator@vsphere.local`. Keep its password safe |
| vCenter, with **strict** lockdown | You can't get into the host. Maybe you must install it again |
| A signature, with **Secure Boot** | The host doesn't start |

## Encrypt a Machine

Give it a storage policy with encryption. The first time, it must be **off**. The guest doesn't notice anything.

| Encrypted | Not encrypted |
|---|---|
| Disks with this policy | Log files |
| Swap, snapshot memory, NVRAM | Most of the settings files (VMX) |
| Core dumps of the host | The running memory |

### Where the Key Lives

| Provider | Needs a key server? | Good for |
|---|---|---|
| **Native** | No. Since 7.0 U2 | Most sites. **Back it up first,** or you can't use it |
| **Standard** | Yes (KMIP) | Sites that have one already |
| **Trusted** (Trust Authority) | Yes, and TPM 2.0 in the hosts | Only version 7 and 8: a separate, trusted cluster checks the hosts before they get keys. **Removed in vCenter 9.0** |

With *Native*, every host in the cluster has the key. So protect the servers against theft. Keep the backup file and its password **away from vCenter**.

### Change the Key

| | Shallow | Deep |
|---|---|---|
| Changes | Only the main key | Both keys |
| Time | Short | Long, writes all data again |
| Machine | Can stay on | **Must be off**, no snapshots |
| Use it | Regularly | If the data key may have leaked |

Right-click the machine → **VM Policies → Re-encrypt** is the shallow one. **Keep the old key** until every machine and backup uses the new one.

**vMotion:** encrypted machines always move encrypted. For the others, choose *Disabled*, *Opportunistic* or *Required*.

Source: [VM encryption](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/virtual-machine-encryption/how-vmcrypt-protects-your-environment.html).

## vTPM: a Security Chip for the Guest

Windows 11 needs it, and BitLocker can use it. The server itself needs **no** chip for this.

- The machine needs EFI firmware, hardware version 14 or later, and a key provider in vCenter
- It encrypts the small files of the machine, but **not its disks**
- **Before you move or restore it elsewhere,** the same key provider must be there

Source: [vTPM](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-virtual-machines-with-virtual-trusted-platform-module/vtpm-overview.html).

## EFI or BIOS?

Take **EFI** for every new machine. Secure Boot, vTPM, VBS and Windows 11 need it. Boot disks can be larger than 2 TB.

**Don't change it later.** A machine with an installed system probably doesn't start any more.

## VBS: Protect Windows from Inside

Windows keeps passwords in an area that not even an administrator can read (*Credential Guard*).

1. Turn off the machine. **Edit Settings → VM Options → Virtualization Based Security**.
2. Start it, and turn VBS on **in Windows too**, for example with Group Policy.
3. Check with `msinfo32`: it must say **Running**.

It needs EFI and Secure Boot. It costs some speed, so test first.

??? info "Which versions does VBS need?"

    | | Intel | AMD |
    |---|---|---|
    | vSphere | 6.7 | 7.0 U2 |
    | Hardware version | 14 | 19 |
    | Windows 10 | 64-bit | 1809 |
    | Windows Server | 2016 | 2019 |

## Identity Federation

You sign in at Entra ID, Okta, AD FS or PingFederate, with the second factor from there. vCenter never sees the password.

| Provider | Since |
|---|---|
| AD FS | 7.0 |
| Okta | 8.0 U1 |
| Microsoft Entra ID | 8.0 U2 |
| PingFederate | 8.0 U3 |

Set it up under **Administration → Single Sign On → Configuration → Identity Provider**. From the provider, you need the client ID, the secret and the discovery address. vCenter gives you the redirect address.

Other ways to sign in: [Permissions](../vsphere-permissions/index.md#where-do-users-come-from).

## Lockdown Mode

People must go through vCenter, and can't work directly on the host.

| | Normal | Strict |
|---|---|---|
| Console at the server (DCUI) | Works, for users in `DCUI.Access` | **Off** |
| SSH and ESXi Shell, if on | Only users in `DCUI.Access`, and exception users with admin rights | The same |
| vCenter is gone for good | Use the console | **You may have to install the host again** |

**Take *Normal*.** Use *Strict* only if a rule demands it.

- Put one emergency user in `DCUI.Access`
- **Exception users** are for programs such as backup, not for people
- Is vCenter down? Repair vCenter. **Don't restart the host** to get in

Source: [Lockdown mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html).

## Secure Boot

The server starts ESXi only if every part has a valid signature. **Check first,** because one unsigned package stops the host:

```bash
# Only reading. -s: is it on?  -c: could it be on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -s
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
```

Packages with the level *CommunitySupported* don't work with it. How to turn it on: [Lifecycle](../vsphere-lifecycle/index.md#secure-boot-for-esxi).

## For the Exam

| Question | Answer |
|---|---|
| Who makes the data key? | The ESXi host |
| Protocol for key servers | KMIP 1.1 or later |
| vTPM needs | EFI and a key provider |
| Shallow or deep? | Shallow: machine on. Deep: machine off |
| Trust Authority needs | A key server and TPM 2.0. Gone in 9.0 |
| Strict lockdown | DCUI is stopped |
| Federation uses | OIDC and OAuth 2.0 |

## See also

- [vSphere Permissions](../vsphere-permissions/index.md)
- [vSphere Lifecycle](../vsphere-lifecycle/index.md)
- [ESXi — Hardening](../../products/esxi/security/hardening.md)
