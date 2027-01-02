---
tags:
  - security
  - vcenter
  - vmware
  - vsphere-8
description: "Make vCenter safer: the settings Broadcom recommends for sign-in, TLS, the firewall, logs and lockdown mode, and what each one can break."
---
# vCenter Security — Hardening

<div class="kb-summary">
The settings that matter most, with the value Broadcom recommends and what can go wrong.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Updates\nand a backup"
b: "2. Who can\nreach it?"
c: "3. Who can\nsign in?"
e: "4. Logs to\nanother server"
f: "5. TLS and\nlockdown mode"
a -> b -> c -> e -> f
```

**Start at the top.** Steps 1 to 4 rarely break anything. Step 5 can lock people or systems out.

The values come from Broadcom's [Security Configuration Guide](https://github.com/vmware/vcf-security-and-compliance-guidelines/tree/main/security-configuration-hardening-guide) for version 8. Version 9 has its own guide in the same place.

## Before you begin

- **Access:** a member of the *Administrators* group in vCenter Single Sign-On
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

## The Short List

| Setting | New system | Recommended |
|---|---|---|
| Updates | old | current |
| Backup | none | every day |
| SSH | off | off |
| Firewall (port 5480) | open to all | only your admin network |
| Logs to another server | no | yes |
| Time servers | none | 4, or 1. **Never 2** |
| TLS profile | `COMPATIBLE` | `NIST_2024` |
| Client signs out after | 120 minutes | 15 minutes |

**Why never two time servers?** When they disagree, nobody knows which one is right.

## Sign-In Rules

*Administration → Single Sign On → Configuration → Local Accounts*. They only apply to accounts in vCenter itself (`vsphere.local`). Accounts from Active Directory follow the rules there.

| Setting | New system | Recommended |
|---|---|---|
| Shortest password | 8 | 15 |
| Longest password | 20 | 64 |
| Password ends after | 90 days | 9999 days |
| Wrong tries before a lock | 5 | 5 |
| Counted within | 180 seconds | 900 seconds |
| Unlocks after | 300 seconds | 0 = only by hand |

- **Long beats often.** Changing a good password every 90 days doesn't make it safer. Does your company or an auditor ask for 90 days? Then keep 90
- **Unlock by hand** has a risk: someone can lock accounts on purpose. Know first who can unlock them
- **Longer passwords:** other VMware products may not expect them, and an installation can fail. Test first
- **Separate the rights:** use Active Directory to check **who** someone is, and groups in vCenter to decide **what** they may do. Then a stolen domain admin isn't also a vCenter admin

Each person uses their own account. Keep `administrator@vsphere.local` in a safe place for emergencies.

## Who Can Reach vCenter

| Port | For | Allow only |
|---|---|---|
| 443 | vSphere Client and API | admins, backup, monitoring, automation, hosts |
| 5480 | management page | admins |
| 22 | SSH | admins, and normally off |

vCenter has its own firewall: port 5480, then *Firewall*.

!!! danger "Allow yourself first"
    Add the rule that lets **you** in before the rule that blocks the rest. Otherwise you lock yourself out.

These rules only filter what comes **in**. Use your network firewall for what goes out. All ports: [Ports](../architecture/ports.md).

## Logs

1. Port 5480 → *Syslog* → *Configure*
2. Enter the server. Up to three are possible. Choose **TLS** if the server can do it
3. *Send Test Message*, and check on the log server that it came in

vCenter keeps its own events for **30 days**. That's also what Broadcom recommends, because the long history belongs on the log server. Keeping more in vCenter makes the database grow.

**Worth a warning from your log server:** many failed sign-ins, a changed permission, any use of `administrator@vsphere.local`, and lockdown mode or SSH switched on or off.

## TLS

Since **8.0 U3** you choose a profile. Old TLS 1.0 and 1.1 are off in every one of them.

| Profile | TLS | For |
|---|---|---|
| `COMPATIBLE` | 1.3 and 1.2 | the default |
| `NIST_2024` | 1.3 and 1.2, only strong ciphers | recommended |
| `NIST_2024_TLS_13_ONLY` | only 1.3 | version 9 |

**On vCenter:** *Developer Center → API Explorer → appliance → tls/profiles/global*. `GET` shows the profile. `PUT` changes it, and **restarts the vCenter services**.

**On a host:** put it in maintenance mode, change it, then restart it.

```bash
# Which profile is in use? Only reading
esxcli system tls server get
esxcli system tls client get
```

Older backup or monitoring tools may no longer connect. Test them, and go back to `COMPATIBLE` if needed.

The old tool (*TLS Reconfiguration Utility*) is replaced by these profiles. Source: [vSphere TLS](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/managing-tls-protocol-configuration-with-the-tls-reconfiguration-utility.html).

**Test from your own computer:**

```bash
# Must fail
openssl s_client -connect vcenter.example.local:443 -tls1_1
# Must work
openssl s_client -connect vcenter.example.local:443 -tls1_2
```

## Lockdown Mode on Hosts

With lockdown mode, you manage a host only through vCenter.

| Mode | Console of the host | Recommended |
|---|---|---|
| Off | works | no |
| **Normal** | works for a few people | **yes** |
| Strict | stopped | only with a tested plan |

!!! danger "Strict mode: you could have to reinstall the host"
    Is vCenter gone for good, and SSH or the exception users weren't ready? Then Broadcom's only way is to [reinstall the host](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html).

**Two lists decide who still gets in:**

- **`DCUI.Access`:** people who may use the host console in an emergency. They don't need to be administrators on the host
- **Exception Users:** for service accounts, such as backup. **Don't** add administrators, because that "defeats the purpose"

**One host at a time:**

1. Write down the mode, both lists, and whether SSH and the Shell are on
2. Find everything that signs in to the host directly: backup, monitoring, hardware tools
3. Test that vCenter works, and that your emergency account can use the host console
4. Get approval. Keep one vCenter session open
5. *Host → Configure → Security Profile → Lockdown Mode → Edit*
6. Test vCenter, the console, backup and monitoring again. **Something fails or isn't clear? Stop and get help**

Lockdown mode closes the open sessions of everyone who isn't an Exception User with administrator rights. Source: [Lockdown Mode Behavior](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html).

```powershell
# Only reading, for one host. $conn is your vCenter connection
Get-VMHost -Name "<esxi-host>" -Server $conn -ErrorAction Stop |
    Select-Object Name, @{N="Lockdown";E={$_.ExtensionData.Config.LockdownMode}}
```

A blank answer or an error means the check failed. And the mode alone doesn't prove that your emergency way in works.

??? info "Did you use the old command from this page?"

    An older version of this page had a command that switched on lockdown mode on **every host in a cluster**, without testing another way in.

    - Keep every open vCenter, host and console session open
    - Don't repeat it, and don't try to undo it on your own
    - Test vCenter and the emergency console from a **new** session
    - Tell the VMware and security teams which hosts it was, and when. Is someone locked out? Treat it as an emergency, and call support

## Security Advisories

- **Sign up for the emails:** [VMware Security Advisories](https://www.broadcom.com/support/vmware-security-advisories). There is no RSS feed
- Agree with your security team how fast you update. vCenter comes first, because whoever has vCenter has everything

## Verify

- You can still sign in, also with the emergency account
- Backup, monitoring and automation still connect
- From a network that isn't allowed, ports 5480 and 22 don't answer
- A test message arrives on the log server

## See also

- [vCenter Security — Access Control](access-control.md)
- [vCenter Security — Authentication](authentication.md)
- [ESXi Security — Hardening](../../esxi/security/hardening.md)
- [vCenter — Health Checks](../operations/health-checks.md)
