---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "Make ESXi safer: the settings Broadcom recommends for Secure Boot, the firewall, logs, sessions and software packages."
---
# ESXi — Hardening

<div class="kb-summary">
The settings worth changing, with the value Broadcom recommends and what each one can break.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Updates"
b: "2. Secure Boot\nand TPM"
c: "3. Logs to\nanother server"
e: "4. Firewall\nand sessions"
f: "5. TLS and\nlockdown mode"
a -> b -> c -> e -> f
```

The values come from Broadcom's [Security Configuration Guide](https://github.com/vmware/vcf-security-and-compliance-guidelines/tree/main/security-configuration-hardening-guide) for version 8. Version 9 has its own guide in the same place.

## Before you begin

- **Access:** the *Administrator* role on the host
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

## What You Should Change

| Setting | New host | Recommended |
|---|---|---|
| Updates | old | current |
| Secure Boot | off | on |
| Only run installed software | off | on |
| Logs to another server | no | yes |
| Audit records | off | on |
| Time servers | none | 4, or 1. **Never 2** |
| Idle session ends after | never | 900 seconds |
| SSH switches itself off after | never | 600 seconds |
| Firewall | open to all addresses | only your networks |
| TLS profile | `COMPATIBLE` | `NIST_2024` |
| Lockdown mode | off | Normal |

**Already right on a new host:** SSH and Shell off, a lock for 900 seconds after 5 wrong tries, 5 old passwords remembered, and old TLS versions off. Just check that nobody changed them.

## Secure Boot and TPM

**Secure Boot** only starts signed software. A **TPM** chip (2.0) lets vCenter check that the host started cleanly.

```bash
# Is it on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -s
# Could it be switched on?
/usr/lib/vmware/secureboot/bin/secureBoot.py -c
# Is the TPM in use?
esxcli hardware trustedboot get
# Is the host's own configuration protected?
esxcli system settings encryption get
```

1. Run the second command. It must say *Secure boot can be enabled*
2. **Save the recovery key** of the host: [ESXi — Encryption](encryption.md)
3. Maintenance mode, then switch Secure Boot on in the server's own setup (UEFI)
4. Start the host, and run the first command again

!!! danger "No more password reset"
    With Secure Boot and a TPM you can't reset a lost root password on the host itself. Only [vCenter can help](../../../topics/scenarios/forgotten-root-password.md) then. Keep the passwords and recovery keys safe, **outside** this host.

**Check in vCenter:** data center or cluster → *Monitor → Security → Attestation*. Did it fail? Find out what changed, for example a firmware update, **before** you trust the host again.

Sources: [KB 393506](https://knowledge.broadcom.com/external/article/393506), [KB 369525](https://knowledge.broadcom.com/external/article/369525).

## Logs

Without another server, you can lose the logs when the host breaks, or when an intruder deletes them.

```bash
# Where do the logs go now? Only reading
esxcli system syslog config get
# Send them to another server, with TLS
esxcli system syslog config set --loghost="ssl://syslog.example.local:6514"
esxcli system syslog reload
# Open the firewall for it
esxcli network firewall ruleset set --ruleset-id syslog --enabled true
```

- **With TLS,** the host must trust the certificate of the log server. Can your log server do only `tcp://` or `udp://`? Then use port 514
- **Audit records** are a second, smaller log of security events. They're off at the start: [Audit records](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/managing-esxi-audit-records.html)
- **Check** that the messages really arrive

## Firewall

```bash
# Is it on, and what is allowed? Only reading
esxcli network firewall get
esxcli network firewall ruleset list
```

The list has two extra columns since 8.0 U2: what **you** may change, and what the host manages itself. *Owned by system service* is normal, not a fault ([KB 384384](https://knowledge.broadcom.com/external/article/384384)).

**Limit who may connect:** *Host → Configure → System → Firewall → Edit*. Open the service, untick *Allow connections from any IP address*, and enter your networks.

| Rule | Port | Allow |
|---|---|---|
| `sshServer` | TCP 22 | admin network |
| `webAccess` | TCP 80 | admin network |
| `vSphereClient` | TCP 443, 902 | admin network, **vCenter, backup** and monitoring |

!!! danger "Don't switch off every rule you don't know"
    An older version of this page said so. But vMotion, iSCSI, Fault Tolerance, replication and vSAN all need their own rules. And without `vpxHeartbeats` (**UDP 902** to vCenter), vCenter shows the host as *Not responding* after 60 seconds ([KB 323612](https://knowledge.broadcom.com/external/article/323612)).

All ports: [Ports](../architecture/ports.md).

## Software Packages

| Level | Signed by | In production |
|---|---|---|
| `VMwareCertified` | VMware, fully tested | yes |
| `VMwareAccepted` | VMware | yes |
| `PartnerSupported` | the vendor | yes. This is the default |
| `CommunitySupported` | **nobody** | **no** |

```bash
# What is allowed, and what is installed? Only reading
esxcli software acceptance get
esxcli software vib list
```

**`PartnerSupported` is fine.** Broadcom recommends it or higher. Many drivers and storage plug-ins use it, so a stricter level can block them.

**Only run installed software:** `VMkernel.Boot.execInstalledOnly` stops programs that weren't installed as a package. Much malware for ESXi is one of those. Needs a restart.

## Sessions and Passwords

*Host → Configure → System → Advanced System Settings*:

| Setting | Recommended |
|---|---|
| `UserVars.ESXiShellInteractiveTimeOut` | 900 |
| `UserVars.ESXiShellTimeOut` | 600 |
| `Security.AccountLockFailures` | 5 |
| `Security.AccountUnlockTime` | 900 |
| `Security.PasswordHistory` | 5 |
| `Config.Etc.issue` | a warning text from your legal team |

What the first two do: [SSH and the ESXi Shell](access-control.md#ssh-and-the-esxi-shell).

## TLS

Since 8.0 U3 you choose a profile. The change needs maintenance mode and a **restart**, and old tools may no longer connect.

```bash
# Which profile is in use? Only reading
esxcli system tls server get
```

More: [TLS on vCenter and hosts](../../vcenter/security/hardening.md#tls).

## Keep All Hosts the Same

Use **vSphere Configuration Profiles**. Host Profiles still work in version 9, but Broadcom will [remove them](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/host-profiles/what-are-vsphere-host-profiles.html) later.

**Checking** is safe. **Applying** can change network and storage, and may need a restart. So do one host at a time, as on the [vSAN page](../../vsan/security/hardening.md#keep-all-hosts-the-same).

## Verify

- vCenter shows the host as connected, and *Attestation* is fine
- vMotion, storage, backup and monitoring still work
- Log messages arrive on the other server
- You can still sign in, also with the emergency account

## See also

- [ESXi Access Control](access-control.md)
- [ESXi — Authentication](authentication.md)
- [ESXi — Encryption](encryption.md)
- [ESXi — Health Checks](../operations/health-checks.md)
