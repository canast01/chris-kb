---
tags:
  - deployment
  - linux
search:
  boost: 1.5
description: "Build a new Linux server: choose a version, plan the disks, install, set the network and time, register, secure it, and hand it over."
---
# Linux Server — Initial Deployment

<div class="kb-summary">
Build a new Linux server that is up to date, secure and ready to hand over.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Plan"
b: "Install"
c: "Network and time"
d: "Register and update"
e: "Secure it"
f: "Join the directory"
g: "Verify and hand over"
a -> b -> c -> d -> e -> f -> g
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** the console of the server or virtual machine, and a root password or an administrator account
- **Changes:** the name, IP address and DNS record agreed, and firewall rules requested
- **Names:** replace anything in `<angle_brackets>` with your own value

Building more than a few servers? Use a template, Kickstart (RHEL) or autoinstall (Ubuntu), so that they're all the same.

## 1. Plan

**Version.** Take the newest one that your application supports. Check the [support dates](../operations/common-issues/index.md#support-dates).

RHEL 10 and Rocky 10 need a newer processor (x86-64-v3). On a virtual machine, an old CPU compatibility setting can hide it.

**Disks.** Use LVM, so that you can grow volumes later:

| Part | Size to start with |
|---|---|
| `/boot` | 1 GB on RHEL 9, 2 GB on RHEL 10 |
| `/boot/efi` | About 600 MB |
| `/` | 20 GB or more |
| `/var` | Its own volume, so that logs can't fill `/` |
| Application data | Its own disk |
| Swap | The same as memory up to 8 GB, at least 4 GB above that. Ask your database vendor |

Leave some space free in the volume group. XFS can grow, but not shrink.

## 2. Install

1. Download the image from the vendor, and check its checksum.
2. Start from it, and choose **Minimal Install** (RHEL and Rocky) or **Ubuntu Server**.
3. Set the disks, the time zone and the name.
4. Make an administrator account. Leave root logins over SSH off.
5. If you need disk encryption, choose it now. It's much harder later.

## 3. Network and Time

- [Set a fixed IP address](../operations/procedures/index.md#set-a-fixed-ip-address)
- [Set the time servers](../operations/procedures/index.md#set-the-time-servers)

```bash
hostnamectl set-hostname <full_server_name>
getent hosts <full_server_name>
timedatectl
```

## 4. Register and Update

RHEL 8.8 and later:

```bash
rhc connect --activation-key <key_name> --organization <organization_id>
```

If you use Red Hat Satellite, follow its own steps. You no longer attach a subscription: Red Hat ended that in 2025, so skip `--auto-attach` in old guides. Don't put your password on the command line, because it stays in the history.

RHEL and Rocky:

```bash
dnf upgrade
reboot
```

Ubuntu:

```bash
apt update
apt full-upgrade
reboot
```

If you have Ubuntu Pro, connect it with `pro attach`.

## 5. Secure It

1. [Set up SSH keys](../operations/procedures/index.md#set-up-ssh-keys), and then [turn off password logins](../security/authentication/index.md#turn-off-password-logins).
2. [Turn on the firewall](../security/hardening/index.md#turn-on-the-firewall).
3. Check that SELinux says `Enforcing`, or that AppArmor is loaded.
4. [Send the logs](../operations/procedures/index.md#send-logs-to-a-central-server) to the central server.
5. [Measure it](../security/hardening/index.md#compare-with-a-benchmark) against the benchmark.

## 6. Join the Directory

If people log in with company accounts, see [Directory integration](../directory-integration/index.md). Limit who can log in right after the join.

## 7. Hand It Over

- Install the backup and monitoring agents
- Make a backup, and **restore a file from it**
- Write down the owner, the purpose, and when it can be restarted
- Add it to the inventory and to the update schedule

## Verify

Restart once more, then:

```bash
systemctl --failed
findmnt --verify
df -hT
timedatectl
ss -tulpn
journalctl -b -p err --no-pager
```

- No failed services, and the clock is in sync
- Only the ports you expect are open
- You can log in with a key, but not with a password or as root
- Monitoring sees the server

## See also

- [Health checks](../operations/health-checks/index.md)
- [Hardening](../security/hardening/index.md)
- [Install and upgrade](../operations/install-upgrade/index.md)
