---
tags:
  - esxi
  - security
  - vmware
  - vsphere-8
description: "Who may sign in to an ESXi host: local accounts, emergency access, lockdown lists, SSH, and roles in vCenter."
---
# ESXi Access Control

<div class="kb-summary">
Who may sign in to a host, how to keep an emergency way in, and how to change a root password safely.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "Every day:\nvCenter and a role"
s: "Backup, monitoring:\nservice account"
e: "vCenter is gone:\nhost console"
h: "ESXi host"
v -> h
s -> h
e -> h
```

**Every day, people sign in to vCenter, not to the host.** vCenter checks who may do what, and writes it down.

| Who | How | Needs |
|---|---|---|
| Admins | vCenter | a role in vCenter |
| Backup, monitoring | directly, only if they must | a local account, and the *Exception Users* list |
| Emergency | the host console (DCUI) | a local account, and the `DCUI.Access` list |

## Before you begin

- **Access:** the *Administrator* role on the host
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

## Roles in vCenter

- Give a role to a **group**, not to a person
- Give it on a **cluster or folder**, not at the top
- Backup and monitoring get only what their vendor lists. *Read-only* is often enough for monitoring

```powershell
# A role that may only use machines, for one cluster
New-VIRole -Name "VM-Operator" -Privilege (Get-VIPrivilege -Id "VirtualMachine.Interact.PowerOn","VirtualMachine.Interact.PowerOff","VirtualMachine.Interact.ConsoleInteract")
New-VIPermission -Entity (Get-Cluster "CL-PROD") -Principal "CORP\vm-operators" -Role "VM-Operator" -Propagate:$true
```

More: [vSphere permissions](../../../internals/vsphere-permissions/index.md).

## The Two Lockdown Lists

With [lockdown mode](../../vcenter/security/hardening.md#lockdown-mode-on-hosts), only these accounts still get in directly:

| | `DCUI.Access` | Exception Users |
|---|---|---|
| For | an emergency, when vCenter is gone | service accounts |
| Who | **local** accounts only | local accounts, or single domain accounts |
| Can switch lockdown mode off | **yes, always** | only with administrator rights |
| At the start | `root` | empty |
| Where | *Advanced System Settings* | *Security Profile → Lockdown Mode* |

- **A domain group doesn't work** in the Exception Users. Its members lose their rights in lockdown mode
- **Don't add administrators** to the Exception Users. Broadcom says that "defeats the purpose of lockdown mode"
- Broadcom suggests one named account in `DCUI.Access` instead of `root`, so you can see who it was. Keep its password in a safe

!!! danger "Strict mode stops the host console"
    Then `DCUI.Access` doesn't help you. Is vCenter gone for good, and SSH wasn't ready? You may have to [reinstall the host](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html).

Source: [Accounts in lockdown mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/specifying-accounts-with-access-privileges-in-lockdown-mode.html).

## Local Accounts

```bash
# Show all local accounts, and what they may do. Only reading
esxcli system account list
esxcli system permission list
```

| Account | What it is |
|---|---|
| `root` | the main administrator. A different password on each host |
| `vpxuser` | **vCenter uses it** to manage the host. Never delete or change it |
| `dcui` | the host console uses it. Never delete it |
| Others | find out who uses it **before** you change anything |

**Add an account:** sign in to the host in a browser (`https://<esxi-host>/ui`), then *Manage → Security & users → Users → Add user*. There you type the password in a field. Don't type a password into a command: it can stay in the logs.

## Change the Root Password

1. Find everything that uses it: backup, monitoring, scripts
2. Make a **different** password for each host, and save it in your password safe first
3. Keep one session open. Know your second way in
4. Sign in to **one** host, and run:

```bash
# Asks for the new password twice
passwd root
```

5. Test the new password in a **new** window. Check backup and monitoring
6. Everything works? Only now close the first session, and go to the next host

??? info "Did you use the old password command from this page?"

    An older version of this page set the **same example password on every host** it found. That password was public.

    - Treat those hosts as open to others. Tell the security team straight away
    - Change the password on each host, one at a time, as above
    - Look in the logs for sign-ins that nobody can explain

## SSH and the ESXi Shell

**Normally off.** Need them? *Host → Configure → System → Services*. Switch them on, do the work, and switch them off.

Two limits switch them off for you, if you forget:

| Setting | What it does | Recommended |
|---|---|---|
| `UserVars.ESXiShellTimeOut` | the **service** stops | 600 seconds |
| `UserVars.ESXiShellInteractiveTimeOut` | an **idle session** ends | 900 seconds |

Set them in *Host → Configure → Advanced System Settings*. Then restart the SSH and Shell services, because only then they count. An open session keeps running when the service stops.

**Only from your admin network:** *Host → Configure → System → Firewall → Edit → Secure Shell*. Untick *Allow connections from any IP address*, and enter your network. Use the vSphere Client for this. Over SSH you could lock yourself out halfway.

??? info "Did you use the old SSH commands from this page?"

    An older version of this page could switch off SSH and the Shell on **every host it found**, without testing another way in.

    - Keep every open session open. Don't repeat it, and don't try to undo it on your own
    - Test vCenter and the host console from a **new** session
    - Check backup and hardware tools that use SSH

## Who Was Here?

| Log | Shows |
|---|---|
| `/var/log/auth.log` | sign-ins |
| `/var/log/shell.log` | commands typed in the Shell |
| `/var/log/hostd.log` | what came in through the client or the API |

```bash
# The last sign-ins. Only reading
grep -iE "accepted|failed|invalid" /var/log/auth.log | tail -30
# The last commands
tail -20 /var/log/shell.log
```

An intruder can delete these files. So send them to another server too: [Logs](hardening.md#logs).

## Verify

- You can sign in to vCenter and manage the host
- The emergency account can use the host console
- Backup and monitoring still work
- SSH is off, and the limits are set

## See also

- [ESXi — Authentication](authentication.md)
- [ESXi — Hardening](hardening.md)
- [vCenter Security — Hardening](../../vcenter/security/hardening.md)
