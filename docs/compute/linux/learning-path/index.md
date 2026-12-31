---
tags:
  - learning-path
  - linux
description: "Learn Linux server administration in five stages: how it works, build one, run it, secure it and fix it."
---
# Linux — Learning Path

<div class="kb-summary">
The order to read the Linux pages in, and what you should be able to do after each stage.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. How it works"
b: "2. Build one"
c: "3. Run it"
d: "4. Secure it"
e: "5. Fix it"
a -> b -> c -> d -> e
```

**Use a test server that you can break.** Rocky Linux and Ubuntu are free, and a small virtual machine is enough. Take a snapshot before each exercise.

## Stage 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md), [Ports](../architecture/ports.md)

**Remember:**

- The start order is: firmware, boot loader (GRUB), kernel, initramfs, systemd.
- systemd starts and watches the services. `systemctl` controls them, and `journalctl` shows their logs.
- LVM sits between disks and file systems, so you can **grow** a volume while it's in use. XFS can't be made smaller.
- SELinux (RHEL) and AppArmor (Ubuntu) can block a program even if the file permissions are right.

**You're ready when** you can say what happens between pressing the power button and the sign-in prompt.

## Stage 2: build one

**Read:** [Deploy](../deploy/index.md), [Install and Upgrade](../operations/install-upgrade/index.md)

**Remember:**

- Automatic installs use **Kickstart** on RHEL and Rocky, and **autoinstall** on Ubuntu Server. The older preseed is for Debian.
- Give `/var` its own volume, so full logs don't stop the whole system.
- Set the network with `nmcli` on RHEL, and with **netplan** on Ubuntu Server. RHEL 10 doesn't read the old `ifcfg` files.

**You're ready when** you can build the same server twice and get the same result.

## Stage 3: run it

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [CLI Reference](../operations/cli-reference/index.md), [Backup and Restore](../operations/backup-restore/index.md), [Scripts](../operations/scripts/index.md)

**Remember:**

- Check failed services, errors, disk space **and inodes**.
- A new kernel is used only after a restart.
- An LVM snapshot is on the same disks, so **it isn't a backup**.
- **Only a real restore proves a backup.**

**You're ready when** you have grown a file system while it was in use, and restored a deleted file from a backup.

## Stage 4: secure it

**Read:** [Authentication](../security/authentication/index.md), [Access Control](../security/access-control/index.md), [Encryption](../security/encryption/index.md), [Hardening](../security/hardening/index.md), [Directory Integration](../directory-integration/index.md)

**Remember:**

- Sign in with SSH keys and set `PasswordAuthentication no`. **Test the key in a second session first.**
- Lock accounts after wrong passwords with `pam_faillock`. The older `pam_tally2` is gone from RHEL 8 and newer.
- Edit `sudo` rules only with `visudo`, which checks them before saving.
- Keep SELinux in `enforcing` mode.

**You're ready when** you can find an SELinux denial in the log and allow only that one thing.

## Stage 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [High CPU](../troubleshooting/high-cpu/index.md), [Known Issues](../troubleshooting/known-issues.md), [Escalation](../troubleshooting/escalation/index.md)

**Remember:**

- Read the log before you restart anything. **A restart can remove the evidence.**
- `strace` slows a program down a lot, so be careful with it in production.
- For support, collect `sos report` on RHEL and Ubuntu, as soon as possible after the problem.

**You're ready when** you can find out why a service failed without searching the internet for the message.

## Next: databases

- [PostgreSQL — Learning Path](../postgresql/learning-path/index.md)
- [MySQL — Learning Path](../mysql/learning-path/index.md)

## See also

- [Linux — Release Notes](../release-notes.md)
- [Ansible](../../../automation/ansible/index.md)

Sources: [Ubuntu Server documentation](https://ubuntu.com/server/docs),
[Ubuntu autoinstall](https://canonical-subiquity.readthedocs-hosted.com/en/latest/intro-to-autoinstall.html),
[netplan](https://netplan.readthedocs.io/en/stable/),
[RHEL life cycle](https://access.redhat.com/support/policy/updates/errata),
[faillock](https://man7.org/linux/man-pages/man8/pam_faillock.8.html)
