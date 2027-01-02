---
tags:
  - linux
  - operations
  - troubleshooting
description: "Reset a forgotten root or user password on RHEL and Ubuntu, with sudo or with a restart and the console, including the SELinux step."
---
# Forgotten Root Password on Linux

<div class="kb-summary">
You forgot the root password of a Linux server. Here is how you set a new one.

*Applies to: RHEL 8, 9 and 10 · Ubuntu LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Can anybody\nuse sudo?" {shape: diamond}
b: "sudo passwd root.\nNo restart"
c: "Is it a\ncloud server?" {shape: diamond}
e: "Use the tools\nof the cloud"
f: "Restart, and use\nthe console"
a -> b: "yes"
a -> c: "no"
c -> e: "yes"
c -> f: "no"
```
## Before you begin

- Look in the password vault first
- With a restart, the server is **down** for some minutes. Ask the owner
- You need the **console**: vSphere, iDRAC or iLO. SSH isn't enough
- Is the disk encrypted? Then you need its password too
- Make a backup, or a snapshot of the VM

## Without a Restart

If you or a colleague can use `sudo`:

```bash
sudo passwd root
```

Many servers don't need a root password at all. Ubuntu has none by default, and you work with `sudo`.

## RHEL: with a Restart

From [Red Hat's guide](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_basic_system_settings/managing-users-and-groups_configuring-basic-system-settings):

1. Restart the server. In the boot menu, press **e**
2. Go to the line that starts with `linux`. Add `rd.break` at its end
3. Press **Ctrl+X**
4. Type these lines one by one. `passwd` asks for the new password:

```bash
mount -o remount,rw /sysroot
chroot /sysroot
passwd
touch /.autorelabel
exit
exit
```

!!! warning "Don't forget `touch /.autorelabel`, and don't switch off"
    Without it, SELinux can refuse the **right** password. With it, the next start takes longer, on big disks much longer. The server then restarts by itself.

## Ubuntu: with a Restart

From [Ubuntu's help](https://wiki.ubuntu.com/Recovery_mode):

1. Restart. Hold **Shift** (BIOS), or press **Esc** several times (UEFI), until the boot menu shows
2. Choose **Advanced options**, and then a line with *recovery mode*
3. Choose **root**. Then type, with the name of the user:

```bash
mount -o remount,rw /
passwd <user>
reboot
```

## It Doesn't Work

| What you see | Why |
|---|---|
| The boot menu asks for a password | it's protected. Start from the installation disk, and choose *Rescue* |
| The new password is refused | the SELinux step is missing (RHEL), or the account is locked: `faillock --user root --reset` |
| Root works at the console, but not with SSH | normal. `PermitRootLogin` is often off. Use your own account and `sudo` |

## Verify

- Sign in at the console with the new password
- The services of the server run: `systemctl --failed` shows nothing
- The password is in the vault

**Remember:** whoever has the console can do this too. So protect the access to vSphere, iDRAC and iLO.

## See also

- [Linux: Common Issues](../../troubleshooting/common-issues/index.md)
- [Forgotten password of vCenter or ESXi](../../../../virtualization/vmware/topics/scenarios/forgotten-root-password.md)
