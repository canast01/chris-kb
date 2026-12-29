---
tags:
  - linux
  - operations
description: "Update RHEL, Rocky and Ubuntu servers, go back if an update fails, move to a new major version with Leapp or do-release-upgrade, and retire servers."
---
# Linux — Install & Upgrade

<div class="kb-summary">
Install updates with a way back, move to a new version, and retire old servers.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Back up and check the server"
b: "Install the updates"
q: "Restart needed?" {shape: diamond}
r: "Restart in the agreed time"
c: "Check services and application"
a -> b -> q
q -> r: "Yes"
q -> c: "No"
r -> c
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`, and access to the console in case the network fails
- **Changes:** get approval, agree on a time, and check that you have a recent backup
- **Names:** replace anything in `<angle_brackets>` with your own value

To build a new server, see [Initial deployment](../../deploy/index.md).

## Before Every Update

1. Check that the server is healthy now. Otherwise you can't tell what the update broke:

    ```bash
    systemctl --failed
    df -h / /boot /var
    ```

2. Take a backup. For a virtual machine, a short-lived snapshot is a quick way back. Remove it after a day or two.
3. Note the versions:

    ```bash
    uname -r
    rpm -qa | sort > /root/packages-before.txt   # RHEL and Rocky
    dpkg -l > /root/packages-before.txt          # Ubuntu
    ```

4. Update test servers first, then production in small groups.

## Update RHEL and Rocky

```bash
dnf check-update
dnf upgrade
```

Read the list before you answer yes. For security fixes only:

```bash
dnf upgrade --security
```

`--security` needs advisory data in the repository. RHEL has it. On other systems, first check that `dnf updateinfo list` shows something.

Does it need a restart?

```bash
dnf needs-restarting -r
```

It says so in words, and ends with code `1` if a restart is needed.

## Update Ubuntu

```bash
apt update
apt list --upgradable
apt upgrade
```

`apt upgrade` installs **all** updates, not just security fixes. Ubuntu installs the security ones by itself every day, with `unattended-upgrades`. See what it would do:

```bash
unattended-upgrade --dry-run --debug
```

Does it need a restart?

```bash
cat /run/reboot-required /run/reboot-required.pkgs
```

"No such file" means no.

## Check After an Update

```bash
uname -r
systemctl --failed
journalctl -b -p err --no-pager | tail -30
```

Then ask the owner to test the application.

## Go Back

| What went wrong | Way back |
|---|---|
| The new kernel | Start the older one, below |
| One application package | `dnf history undo <id>`, or install the older version |
| Many system packages | Restore the snapshot or the backup |

Red Hat [doesn't support](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/managing_software_with_the_dnf_tool/index) going back with `dnf history undo` for system packages such as the kernel, glibc and SELinux.

### Go back to the older kernel

1. Restart, and choose the older kernel in the boot menu on the console.
2. If it works, make it the default on RHEL and Rocky:

    ```bash
    ls /boot/vmlinuz-*
    grubby --set-default /boot/vmlinuz-<version>
    grubby --default-kernel
    ```

3. Report the problem. The old kernel misses security fixes, so don't stay on it.

## Move to a New RHEL Version

You go up one major version at a time, with **Leapp**. RHEL 8 can't go straight to 10.

| From | To |
|---|---|
| RHEL 8.10 | 9.6, 9.8 or 9.9 |
| RHEL 9.6 | 10.0 |
| RHEL 9.8 | 10.2 |
| RHEL 9.9 | 10.3 |

These paths were checked in December 2026. SAP systems have fewer. Check the current lists for [RHEL 9](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/upgrading_from_rhel_8_to_rhel_9/index) and [RHEL 10](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/upgrade-supported_upgrade_paths). RHEL 10 also needs a newer processor (x86-64-v3).

1. Make a full backup, and **test the restore**. There's no undo.
2. Ask each application's vendor if it supports the new version.
3. Update the server, and restart it:

    ```bash
    dnf install leapp-upgrade
    dnf update
    reboot
    ```

4. Turn off antivirus, hardware watchdogs, and tools that manage settings, such as Puppet. A restart halfway can destroy the system.
5. Make the report. This step doesn't upgrade anything:

    ```bash
    leapp preupgrade
    less /var/log/leapp/leapp-report.txt
    ```

6. Fix every **inhibitor**, then make the report again until there are none.
7. Start the upgrade, and keep the console open:

    ```bash
    leapp upgrade
    reboot
    ```

    The server upgrades during this restart, and then restarts again by itself.

8. Follow the "after the upgrade" steps in Red Hat's guide, and turn on what you turned off.

On Rocky, build a new server and move the application over.

## Move to a New Ubuntu LTS

You go from one LTS to the next. Ubuntu offers it only after the first point release, such as 26.04.1.

1. Make a full backup, and test the restore.
2. Install all updates and restart.
3. Check what's on offer. This changes nothing:

    ```bash
    do-release-upgrade -c
    ```

4. Upgrade from the console, or in `tmux` if you use SSH:

    ```bash
    do-release-upgrade
    ```

5. If it asks about a settings file that you changed, keep your version. Compare the two later.

## Retire a Server

1. Get the owner's written approval.
2. Check that nothing still uses it: `ss -tn` shows live connections. Look on several days, and at the end of the month.
3. Make a last backup, and agree how long to keep it.
4. Turn it off, but keep it for two to four weeks.
5. Take it out of DNS, the load balancer, monitoring and backup jobs, and delete its computer account in Active Directory.
6. Give back its licenses, and update the inventory.
7. Wipe the disks by your company's rules.

## Verify

- The server runs the new kernel (`uname -r`)
- `systemctl --failed` shows nothing new
- The application's owner has tested it
- The snapshot is gone

## See also

- [Server reboot](../runbooks/server-reboot.md)
- [Known issues](../common-issues/index.md) has the support dates
- [Backup and restore](../backup-restore/index.md)
