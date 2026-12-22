---
tags:
  - internals
  - vmware
---
# vSphere Security — Encryption, Identity, and VM Hardening

vSphere security covers a wide range of features from encrypting VM data at rest and in flight, to attestation of ESXi host integrity, to locking down administrative access. This page covers the security features tested on the VCP-DCV 8 exam — including VM Encryption, vSphere Trust Authority, vTPM, VBS, identity federation, lockdown mode, and Secure Boot.

---

## VM Encryption

vSphere VM Encryption encrypts a VM's files on the datastore. The guest OS doesn't notice it.

### How It Works

Two kinds of key are used:

- The **data encryption key (DEK)** encrypts the VM's data. **The ESXi host creates it.**
- The **key encryption key (KEK)** protects the DEK. It comes from the key provider.

With a standard key provider:

1. vCenter asks the key server for a KEK.
2. vCenter passes the KEK to the hosts in the cluster. vCenter itself keeps only the key's ID.
3. The host creates the DEK and encrypts the VM's data with it.
4. The host encrypts the DEK with the KEK and stores the encrypted DEK next to the data.

**If you lose the KEK, you lose the data.**

### What Gets Encrypted

| Item | Encrypted? |
|---|---|
| Virtual disks (VMDK data) | Yes, if the disk uses an encryption policy |
| VM files such as NVRAM, swap and snapshot memory | Yes |
| Core dumps on hosts with encryption mode on | Yes |
| Most of the VMX and VMSD configuration files | **No** |
| Most of the disk descriptor file | **No** |
| Log files | **No** |
| Running memory (RAM) | No |

### Key Providers

| Type | Key server needed? | Where the key is kept |
|---|---|---|
| Standard | Yes, a KMIP key server | On the key server |
| Trusted (vSphere Trust Authority) | Yes, a KMIP key server | On the key server. Only hosts that pass a check get keys |
| Native | No. Included from vSphere 7.0 Update 2 | vCenter creates it and copies it **to every host in the cluster** |

**Back up a Native Key Provider before you use it.** vSphere won't let you use it until you do. Keep the backup file and its password in a safe place, away from vCenter. You may need them after a disaster.

> **VCP-DCV Exam Note:** A Native Key Provider needs no key server. Because the key stays on the hosts, physical security of the servers matters more. You can limit it to hosts with a TPM.

### Encrypted vMotion

For VMs that aren't encrypted, you choose **Disabled**, **Opportunistic** (used if both hosts support it) or **Required** (vMotion fails without it) under **Edit Settings → VM Options → Encryption**. **Encrypted VMs always use encrypted vMotion.**

### Encryption Policies

To encrypt a VM, give it a storage policy that includes encryption. The VM must be powered off when you encrypt it for the first time.

Sources: [How VM Encryption Protects Your Environment](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/virtual-machine-encryption/how-vmcrypt-protects-your-environment.html), [encryption process](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/virtual-machine-encryption/encryption-process-flow.html), [comparison of key providers](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security-8-0/virtual-machine-encryption/comparison-of-vsphere-key-providers.html) and [back up a Native Key Provider](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/configuring-and-managing-vsphere-native-key-provider/back-up-a-vsphere-native-key-provider.html).

---

## vSphere Trust Authority (vTA)

vSphere Trust Authority (introduced in vSphere 7.0) provides a way to attest the integrity of ESXi hosts and control key release based on that attestation. It is designed for highly regulated environments where you need proof that the ESXi host software has not been tampered with before releasing encryption keys.

### Architecture

vTA uses two separate clusters:

| Cluster | What it does |
|---|---|
| Trust Authority Cluster | A small, tightly controlled cluster. It checks the other hosts and talks to the key server |
| Trusted Cluster | Runs your VMs. Its hosts get keys only after they pass the check |

### When to Use vTA

- Environments with strict regulatory requirements (PCI-DSS, HIPAA, government)
- When you need cryptographic proof that ESXi hosts are running approved software
- When you want to prevent key release to hosts with unauthorized software changes
- When a separate team must control which hosts get keys

vTA is complex to set up. It **still needs an external key server**, and every host in the Trusted Cluster needs a TPM 2.0 chip. For most environments, the Standard or Native Key Provider without vTA attestation is sufficient.

---

## Changing Encryption Keys

| | Shallow recrypt | Deep recrypt |
|---|---|---|
| What changes | Only the KEK | Both the DEK and the KEK |
| Is the data encrypted again? | No | Yes, all of it |
| Time | Short | Long. It depends on the disk size |
| Can the VM be on? | Yes, unless it has IDE controllers | **No. It must be off** |
| Snapshots | Allowed on a single snapshot chain | **Not allowed** |

For a shallow recrypt, use **VM Policies → Re-encrypt** on the VM. Use it for regular key changes, or when you move to another key provider. Use a deep recrypt if the data key itself may have leaked.

**Keep the old key on the key server** until every VM and backup that uses it has been changed.

Sources: [How VM Encryption Protects Your Environment](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/virtual-machine-encryption/how-vmcrypt-protects-your-environment.html) and [encryption interoperability](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/virtual-machine-encryption/virtual-machine-encryption-interoperability.html).

---

## Virtual Trusted Platform Module (vTPM)

A vTPM is a software emulation of a physical TPM 2.0 chip, providing TPM functionality to a virtual machine without requiring a physical TPM on the guest hardware.

### What vTPM Is For

| Use | Detail |
|---|---|
| Windows 11 | Windows 11 needs a TPM 2.0, and a vTPM provides it |
| BitLocker | Can keep its disk keys in the vTPM |
| Measured boot | Start-up measurements are stored in the vTPM |
| Applications | Can store their own keys in the vTPM |

VM Secure Boot is a separate setting. It doesn't need a vTPM.

### vTPM Requirements

| Requirement | Detail |
|---|---|
| Host version | ESXi 6.7 for Windows VMs, or 7.0 Update 2 for Linux VMs |
| vCenter | Required |
| Key provider | Standard, trusted or native |
| VM firmware | EFI |
| VM hardware version | 14 or later |
| Physical TPM in the host | Not needed |

Adding a vTPM encrypts the VM's own files, but **not its disks**.

**Without its key, a VM with a vTPM can't start.** Before you move or restore one to another site, make sure the same key provider exists there.

> **VCP-DCV Exam Note:** A vTPM needs EFI firmware and a key provider in vCenter.

Sources: [What Is a vTPM](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-virtual-machines-with-virtual-trusted-platform-module/vtpm-overview.html) and [create a VM with a vTPM](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-virtual-machines-with-virtual-trusted-platform-module/add-a-virtual-trusted-platform-module-to-a-virtual-machine.html).

### vTPM vs Physical TPM

| | vTPM | Physical TPM |
|---|---|---|
| What it is | Software. Its data is in the VM's encrypted NVRAM file | A chip in the server |
| Who uses it | One VM | Only ESXi |
| Moves with the VM | Yes | No |
| Needed for vTA | No | Yes, in the Trusted Cluster |

---

## BIOS vs UEFI Firmware

Each VM has a firmware type that determines how it boots and what security features are available.

### Comparison

| Feature | BIOS | EFI (UEFI) |
|---|---|---|
| Boot process | MBR → bootloader | UEFI firmware → EFI partition → bootloader |
| Secure Boot support | No | Yes |
| vTPM support | No | Yes |
| VBS support | No | Yes |
| Disk partition scheme | MBR (max 2 TB) | GPT (no practical limit) |
| Windows 11 support | No | Yes |
| Max boot disk | 2 TB | 64 TB+ |

### Changing Firmware Type

The firmware type can only be changed when the VM is powered off. **Don't change it on a VM that already has an operating system.** The VM probably won't start, and Broadcom says you must [reinstall the guest OS](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-single-host-management-vmware-host-client/configure-virtual-machine-hardware-in-the-vmware-host-client/securing-virtual-machines-in-the-host-client/enable-or-disable-vbs-for-an-existing-vm-in-the-host-client.html). Choose the firmware when you create the VM.

```text
vSphere Client (VM must be powered off):
  VM → Edit Settings → VM Options → Boot Options → Firmware
  → Change from BIOS to EFI
```

> **VCP-DCV Exam Note:** Changing from BIOS to EFI does NOT automatically install or convert the operating system. A Windows VM will likely fail to boot after a firmware change unless you have also converted the disk from MBR to GPT. On the exam, know that UEFI is required for Secure Boot, vTPM, and VBS — but the firmware change itself requires a power-off.

---

## Virtualization-Based Security (VBS)

VBS is a Windows security feature (Windows 10 1607+ / Windows Server 2016+) that uses the hypervisor to create an isolated secure world within the guest OS itself. Hyper-V technology implements VBS inside Windows — vSphere exposes the necessary nested virtualization features to support this.

### What VBS Provides

- **Credential Guard** — protects Windows credential hashes in isolated secure world
- **HVCI (Hypervisor-Protected Code Integrity)** — prevents unsigned kernel code from running
- **Device Guard** — policy-based application whitelisting enforced by hypervisor

### VBS Requirements in vSphere

| Requirement | Intel hosts | AMD hosts |
|---|---|---|
| vSphere | 6.7 or later | 7.0 Update 2 or later |
| VM hardware version | 14 or later | 19 or later |
| Windows 10 | 64-bit | 64-bit, version 1809 or later |
| Windows Server | 2016 or later | 2019 or later |

The VM also needs EFI firmware and Secure Boot. **A vTPM isn't on Broadcom's list of requirements**, but Windows can protect its keys better with one.

VBS makes the VM work harder, so test performance before you turn it on widely.

Source: [Activate VBS on a VM](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-windows-guest-operating-systems-with-virtual-based-security/enable-virtualization-based-security-on-a-virtual-machine.html).

### Enabling VBS

1. Power off the VM.
2. Go to **Edit Settings → VM Options** and turn on **Virtualization Based Security**. vSphere then turns on the virtual hardware that Windows needs.
3. Start the VM, then **turn on VBS inside Windows too**, for example with Group Policy. It doesn't work without this step.
4. In Windows, run `msinfo32` and check that virtualization-based security is **Running**.

Adding a vTPM is a separate step.

---

## Identity Federation

Traditional vCenter authentication uses LDAP identity sources (Active Directory, OpenLDAP) where vCenter directly queries the directory. Identity Federation replaces this with an external Identity Provider (IdP) using OIDC/OAuth 2.0.

### How Identity Federation Works

```text
Admin browser ──────► vCenter login page
                             │
                    Redirect to external IdP
                             │
                             ▼
                    ┌──────────────────┐
                    │  External IdP    │
                    │  (Okta, ADFS,    │
                    │   Azure AD)      │
                    └──────────────────┘
                             │ IdP authenticates user
                             │ Issues ID token (JWT)
                             ▼
                    vCenter receives token
                    Validates token signature
                    Maps groups → vCenter roles
                             │
                             ▼
                    Admin logged in to vCenter
```

### Federation vs Traditional LDAP

| Feature | Traditional LDAP | Identity Federation (OIDC) |
|---|---|---|
| Protocol | LDAP/LDAPS | OIDC / OAuth 2.0 |
| Credential handling | vCenter queries AD directly | IdP handles credentials — vCenter never sees password |
| MFA support | Requires additional integration | Native (IdP enforces MFA) |
| SSO across apps | Limited | Yes — same IdP session |
| vCenter sees user password | Yes (bind credentials) | No |
| Works with | AD, OpenLDAP | AD FS (7.0), Okta (8.0 U1), Microsoft Entra ID, formerly Azure AD (8.0 U2), PingFederate (8.0 U3) |

> **VCP-DCV Exam Note:** With Identity Federation, vCenter acts as an OAuth 2.0 client — it never receives the user's password. Authentication happens entirely at the IdP. This is a security improvement over LDAP where vCenter must have bind credentials to query Active Directory. Federation also enables native MFA enforcement at the IdP level without additional vCenter configuration.

### Configuring Federation

```text
vSphere Client:
  vCenter → Administration → Single Sign On → Configuration →
  Identity Provider → Set up Federation

  Required inputs:
  - Client ID (from IdP registration)
  - Client Secret
  - IdP discovery URL (OpenID Connect metadata endpoint)
  - Redirect URI (provided by vCenter)
```

**Keep the password for `administrator@vsphere.local` somewhere safe.** You need it if the identity provider is down.

Source: [Identity Provider Federation](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere-sdks-tools/8-0/automation-sdks-programming-guide/authentication-mechanisms/identity-provider-federation-for-vcenter-server.html).

---

## Lockdown Mode

Lockdown mode restricts administrative access to an ESXi host so that all management must go through vCenter, not directly to the host.

### Lockdown Mode Levels

| Mode | Direct SSH | DCUI | vCenter API | ESXCLI (via vCenter) |
|---|---|---|---|---|
| Disabled | Yes | Yes | Yes | Yes |
| Normal lockdown | Limited, if SSH is on | Yes (limited) | Yes | Check your version |
| Strict lockdown | Limited, if SSH is on | No | Yes | Check your version |

**What Broadcom says:**

- **Normal mode:** the host's own console (DCUI) keeps running. Users listed in `DCUI.Access`, and Exception Users with administrator rights, can use it. People who can use it can also turn Normal mode off ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Strict mode:** DCUI is stopped, and Strict mode can only be turned off from the vSphere Client ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **If vCenter is lost in Strict mode:** you can't access the host unless the ESXi Shell and SSH are on **and** Exception Users are set up. **If you can't restore the vCenter connection, you must reinstall the host** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **Open sessions:** when lockdown mode starts, the host closes sessions for everyone except Exception Users with administrator rights ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Exception Users:** this list is for service accounts, such as those used for backups. Adding administrators **"defeats the purpose of lockdown mode"** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **`DCUI.Access`:** this gives emergency DCUI access if vCenter is lost. Its users don't need administrator rights on the host ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).

The 8.0 guide doesn't say what happens if vCenter is lost. Check Broadcom's guide for your exact version.

!!! danger "Unsafe recovery advice removed"
    The old exam note said to restart the host and break into its startup process. **Don't do that. It could cause an outage or data loss.** It also said to recover through DCUI, but Strict mode stops it. Don't restart the host to get around lockdown mode. If vCenter is down, keep every working session open. Contact the VMware and security teams and Broadcom support. Restore the vCenter connection using a tested plan. If that isn't possible, let support plan the next steps. **Don't reinstall the host until the VMs, storage and backups have been checked.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a vendor procedure.

### Exception Users

The exception users list (configured in vCenter for each host) lists accounts that can still access a host in lockdown mode, depending on their permissions. Don't add administrators just for emergency access:

```text
vSphere Client:
  Host → Configure → Security Profile → Lockdown Mode →
  Edit → Exception Users → Add accounts
```

Broadcom says this list is for service accounts, such as those used for backups ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)). Only add an account if its vendor says it needs direct access and the security team approves. **Don't add one just because a monitoring tool uses it.**

---

## Secure Boot for ESXi

With Secure Boot, the server only starts ESXi if every part of it has a valid signature. ESXi 6.5 and later support it.

1. The server's UEFI firmware checks the ESXi bootloader.
2. The bootloader checks the VMkernel.
3. ESXi checks every installed VIB.

**If a VIB isn't signed properly, the host doesn't start.** That's what stops tampered or unsigned code, but it also means you must check the host **before** you turn Secure Boot on.

```bash
# View only: is Secure Boot on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -s

# View only: could Secure Boot be turned on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
```

```text title="What to look for"
-s   Enabled or Disabled
-c   "Secure boot can be enabled" or "Secure boot CANNOT be enabled"
```

**CommunitySupported VIBs don't work with Secure Boot**, because they aren't signed by VMware or a partner. Find out who uses them before you remove any.

See [Secure Boot on the lifecycle page](../vsphere-lifecycle/#secure-boot-for-esxi) for how to turn it on safely.

Sources: [UEFI Secure Boot for ESXi Hosts](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/uefi-secure-boot-for-esxi-hosts.html) and the [validation script](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/esx-upgrade/upgrading-esxi-hosts-upgrade/after-upgrading-or-migrating-hosts-upgrade/enable-secure-boot-on-an-upgraded-esxi-host-upgrade.html).

---

## Quick Reference — Key Facts for VCP-DCV

| Topic | Key fact |
|---|---|
| VM swap encrypted? | Yes. Log files and most of the VMX file aren't |
| Native Key Provider needs a key server? | No. Its key is copied to every host in the cluster |
| Standard Key Provider protocol | KMIP 1.1 or later |
| vTPM requires firmware type | EFI (UEFI) — not BIOS |
| vTPM requires key provider? | Yes — Native or Standard must be configured |
| VBS needs | EFI firmware and Secure Boot. A vTPM is recommended |
| Lockdown normal vs strict | Normal: DCUI accessible; Strict: DCUI blocked |
| Identity Federation protocol | OIDC / OAuth 2.0 |
| Secure Boot blocks | Unsigned VIBs cause boot failure |
| vTA needs | A key server, and TPM 2.0 in the Trusted Cluster hosts |
| Encrypted vMotion options | Disabled / Opportunistic / Required |
| Shallow or deep recrypt | Shallow: new KEK, VM can stay on. Deep: new DEK and KEK, VM must be off |
