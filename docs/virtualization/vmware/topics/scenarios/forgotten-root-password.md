---
tags:
  - esxi
  - scenarios
  - troubleshooting
  - vcenter
  - vmware
description: "Reset a forgotten root password or administrator@vsphere.local password on vCenter, and the root password of an ESXi host, without a new installation."
---
# Forgotten Root Password: vCenter and ESXi

<div class="kb-summary">
You forgot a password for vCenter or ESXi, or the account is locked. Here is how you get back in.

*Applies to: vCenter 7, 8 and 9 · ESXi 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
w: "Which password\nis lost?" {shape: diamond}
v: "vCenter root"
s: "administrator@\nvsphere.local"
e: "ESXi root"
v1: "Use the SSO\nadministrator"
s1: "Use root on\nvCenter"
e1: "Use vCenter"
w -> v -> v1
w -> s -> s1
w -> e -> e1
```
## Before you begin

- **Look in the password vault** first, also at older versions
- **Maybe it's only locked.** Wait 15 minutes without trying again, and then try once. On ESXi, each new try starts the 15 minutes again
- **Who changed it?** If nobody did, ask the security team before you continue
- Get a new backup of vCenter before you change anything there

## vCenter: Root Password

**You know `administrator@vsphere.local`.** Then no restart is needed ([KB 321369](https://knowledge.broadcom.com/external/article/321369)):

1. SSH to vCenter as `administrator@vsphere.local`. SSH is off? Turn it on at `https://<vcenter>:5480`, with the same account
2. Open the shell, and set a new password:

```bash
shell.set --enable true
shell
sudo passwd root
```

3. Is root locked too? Unlock it. On vCenter 8.0 U2 and newer:

```bash
sudo /usr/sbin/faillock --user root --reset
```

On older versions, it's `sudo pam_tally2 --user=root --reset`.

**Only expired?** If you still know the old password, sign in with SSH as root. vCenter asks for a new one. By default, it ends every 90 days ([KB 322247](https://knowledge.broadcom.com/external/article/322247)).

### You Don't Know Any Password

Then you must restart vCenter. The machines go on running, but nobody can manage them for some minutes ([KB 322247](https://knowledge.broadcom.com/external/article/322247)).

1. Sign in to the **ESXi host** that runs vCenter, and open the console of the vCenter machine
2. Make a backup and a snapshot. **More than one vCenter linked together?** Then all of them need a backup, or a snapshot while they are all switched off
3. Restart vCenter. When *Photon OS* shows, press **e**
4. Go to the line that starts with `linux`. Add this at its end: `rw init=/bin/bash`
5. Press **F10**. Then type:

```bash
mount -o remount,rw /
passwd
umount /
reboot -f
```

Is root locked too? Run the unlock command from above, without `sudo`, before `umount`.

6. Test the new password, and delete the snapshot

## vCenter: administrator@vsphere.local

You need root on vCenter for this. Steps: [The account is locked](../../operations/troubleshooting/login-access-issue.md#the-account-is-locked).

## ESXi: Root Password

Nobody can show you the old password. You can only set a new one ([KB 393496](https://knowledge.broadcom.com/external/article/393496)).

!!! danger "Don't follow guides that change files with a boot CD"
    Since ESXi 8, this isn't possible any more. On older versions, it was never supported.

**Is the host *Connected* in vCenter?** Then use one of these:

| Way | When |
|---|---|
| **PowerCLI** | try this first. No extra license |
| **Host Profile** | with an Enterprise Plus license ([KB 323617](https://knowledge.broadcom.com/external/article/323617)) |
| **Configuration Profile** | if the cluster uses them. It changes **all** hosts of the cluster ([KB 404104](https://knowledge.broadcom.com/external/article/404104)) |

### With PowerCLI

It asks for the new password, so it isn't saved in a file ([KB 376979](https://knowledge.broadcom.com/external/article/376979)):

```powershell
Connect-VIServer <vcenter>
$new  = Get-Credential -UserName root -Message 'NEW password for the host'
$cli  = Get-EsxCli -VMHost (Get-VMHost -Name '<host name in vCenter>') -V2
$user = $cli.system.account.set.CreateArgs()
$user.id = 'root'
$user.password = $new.GetNetworkCredential().Password
$user.passwordconfirmation = $new.GetNetworkCredential().Password
$cli.system.account.set.Invoke($user)
```

```text title="What to look for"
true
```

*Only users with shell access can make these changes?* Then the host is protected against this way. Use a profile.

### The Host Isn't in vCenter

Then you must install ESXi again. Use the **same version**, and choose **Preserve VMFS datastore**, so that the machines stay. Move or shut them down first.

## It Is Locked Again and Again

Something still uses the old password: backup, monitoring or a script. On ESXi, look at **Monitor > Events** of the host for the address ([KB 378714](https://knowledge.broadcom.com/external/article/378714)). Change it there first.

## Verify

- Sign in with the new password in a **second** window
- Backup, monitoring and scripts work
- The password is in the vault, and a second person can get it
- No snapshot of vCenter is left

## Avoid It Next Time

- Each host and each vCenter has its own password in the vault
- Put a date in the calendar for passwords that end
- Once a year, test the emergency account

## See also

- [Login and Access Issues](../../operations/troubleshooting/login-access-issue.md)
- [Change the root password of a host](../../products/esxi/operations/host-settings.md#change-the-root-password)
- [Forgotten root password on Linux](../../../../compute/linux/operations/runbooks/forgotten-root-password.md)
