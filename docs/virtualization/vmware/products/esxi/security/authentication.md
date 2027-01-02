---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "How people sign in to an ESXi host: through vCenter, passwords, lockout, SSH keys, Active Directory and the ESX Admins risk, and login texts."
---
# ESXi — Authentication

<div class="kb-summary">
How people sign in to a host, and how to make that safe.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Admin"
v: "vCenter\n(every day)"
h: "ESXi host"
e: "Direct: console or SSH\n(only emergencies)"
p -> v -> h
p -> e -> h
```
## Before you begin

- **Access:** the *Administrator* role on the host
- **Way back:** keep one session open, and know your second way in. These settings can lock you out
- **Test:** one test host first. Then get approval for the others

## The Short Advice

1. Everybody works through **vCenter**, with their own account
2. Turn on [lockdown mode](../../vcenter/security/hardening.md#lockdown-mode-on-hosts), so nobody goes around vCenter
3. SSH and the Shell stay **off**, until you need them
4. `root` has a different, long password on each host, in a password safe
5. Don't join the hosts to Active Directory, unless you have a good reason

Accounts, root password, and switching SSH on and off: [Access Control](access-control.md).

## Passwords

The default allows **7 characters**. That's short. Broadcom's security baseline says 15.

*Host → Configure → System → Advanced System Settings*:

| Setting | Default | Recommended |
|---|---|---|
| `Security.PasswordQualityControl` | `retry=3 min=disabled,disabled,disabled,7,7` | `retry=3 min=disabled,15,15,15,15 max=64 similar=deny passphrase=3` |
| `Security.PasswordHistory` | 5 | 5 |
| `Security.AccountLockFailures` | 5 | 5 |
| `Security.AccountUnlockTime` | 900 seconds | 900 seconds |

- **Test it with your other products.** Broadcom warns that some installers don't expect this rule
- **Each new try starts the 15 minutes again.** Is the password lost? See [Forgotten Root Password](../../../topics/scenarios/forgotten-root-password.md)
- **The lock also hits `root`**, and works for SSH and the API. The console in front of the host doesn't lock. So a tool with an old password can lock `root` again and again
- Old passwords stay as they are. The rule counts for the next change

```bash
# What is set now? Only reading
esxcli system settings advanced list -o /Security/PasswordQualityControl
esxcli system settings advanced list -o /Security/AccountLockFailures
```

Sources: [Passwords and lockout](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/general-security-recommendations/esxi-passwords-and-lockout.html), [Security baseline](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/understanding-vsphere-hardening-and-compliance/understanding-vsphere-security-configuration-guide/esxi-security-controls-reference.html).

??? info "Did you use the old rule from this page?"

    The old text said 12 characters, but its command allowed **7**. Check `Security.PasswordQualityControl` on your hosts.

## SSH Settings

!!! warning "Don't edit `/etc/ssh/sshd_config`"
    Since **8.0 U2**, changes in this file aren't supported, and they don't last. Older versions of this page told you to edit it. Use `esxcli` instead.

```bash
# All settings, only reading
esxcli system ssh server config list
# Example: no port forwarding
esxcli system ssh server config set -k allowtcpforwarding -v no
```

To allow SSH only from some addresses, use the host's [firewall](hardening.md#firewall), not SSH. Source: [KB 408319](https://knowledge.broadcom.com/external/article/408319).

## SSH With a Key

A key is better than a password, if its private half is well kept. It works for local accounts, **not** for Active Directory users.

1. On your computer, make a key with a passphrase. **Ed25519 doesn't work** on ESXi, so use RSA or ECDSA:

```bash
ssh-keygen -t rsa -b 4096 -f ~/.ssh/esxi_emergency
```

2. On the host, add the **public** half:

```bash
esxcli system ssh key add -u root -k "<content-of-the-.pub-file>"
esxcli system ssh key list -u root
```

3. Test it in a **new** window. Somebody leaves the team? Remove their key with `esxcli system ssh key remove`

**Only keys, no password at all?** Broadcom describes it in [KB 450156](https://knowledge.broadcom.com/external/article/450156). Test the key first, or you lock yourself out. More about key types: [KB 394011](https://knowledge.broadcom.com/external/article/394011).

## ESX Admins Group (Security Note)

**Active Directory:** if you do need it: *Host → Configure → System → Authentication Services → Join Domain*. Then give a group a role on the host.

!!! danger "The group *ESX Admins*"
    Before **8.0 U3**, everybody in an AD group with this name is administrator on each joined host. **It's also a risk if the group doesn't exist:** whoever may create groups can make it. Attackers did this (CVE-2024-37085).

**What to do:** update to 8.0 U3 or newer. For 7.0 there's no patch. Until then, change these on each host, as in [KB 369707](https://knowledge.broadcom.com/external/article/369707):

| Advanced setting | Change it to |
|---|---|
| `Config.HostAgent.plugins.hostsvc.esxAdminsGroupAutoAdd` | `false` |
| `Config.HostAgent.plugins.hostsvc.esxAdminsGroup` | empty |
| `Config.HostAgent.plugins.vimsvc.authValidateInterval` | `90` |

Do your own admins use this group? Give another group a role first.

## A Text Before the Sign-In

There are **two** settings. Ask your legal team for the text.

| Setting | Where people see it |
|---|---|
| `Config.Etc.issue` | SSH |
| `Annotations.WelcomeMessage` | the host's console and its web page |

On the console, the text **hides the IP address** and the line about F2 and F12. So write the address into the text.

## Watch for These

Send the logs [to another server](hardening.md#logs), and set an alarm for:

- `root` signs in with SSH
- SSH or the Shell is switched on
- many failed sign-ins
- a new local account, or a new member in an AD group with rights on hosts

How to read the logs on the host: [Who was here?](access-control.md#who-was-here)

??? info "Did you use the old command that deleted an account?"

    Its sample list contained `vpxuser`, which vCenter needs to manage the host. Is a host shown as *Not responding* or *Disconnected* since then? Check `esxcli system account list`, and reconnect the host in vCenter.

## Verify

- You can sign in through vCenter, and with the emergency account
- Backup and monitoring still work
- SSH is off again

## See also

- [ESXi Access Control](access-control.md)
- [ESXi — Hardening](hardening.md)
- [LDAP Integration](../../../../../security/ldap-integration/index.md)
