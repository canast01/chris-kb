---
tags:
  - architecture
  - linux
description: "Linux server standards: names, disks, time, SSH, sudo, packages, logs and a hand-over list."
---
# Linux — Standards

<div class="kb-summary">
What every Linux server should have in common, and why. The steps are on the linked pages.

*Applies to: RHEL and Rocky 9 and 10, Ubuntu 24.04 LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

a: "Same name rules,\ndisks and time"
b: "Same security settings"
c: "Same logs and monitoring"
d: "Checked before\nit goes live"
a -> b -> c -> d
```

!!! note "These are suggestions"
    Your company's rules come first. Write down each exception, with an owner and an end date.

## The Standard

| Area | Standard | Steps |
|---|---|---|
| Version | A supported LTS or main version. All servers of one service have the same | [Support dates](../../operations/common-issues/index.md#support-dates) |
| Name | Lower-case letters, digits and `-`. Forward and reverse DNS match | [Deploy](../../deploy/index.md) |
| Disks | LVM. `/var` and application data are separate from `/` | [Plan](../../deploy/index.md#1-plan) |
| Time | At least two time sources. In an Active Directory domain, use the domain's time | [Set the time servers](../../operations/procedures/index.md#set-the-time-servers) |
| Login | SSH keys or the central directory. No root login, no password login over SSH | [Authentication](../../security/authentication/index.md) |
| Admin rights | Through groups, with `sudo`. Nobody shares an account | [sudo](../../security/access-control/index.md#sudo) |
| SELinux or AppArmor | On. Fix a denial, don't switch it off | [Access control](../../security/access-control/index.md) |
| Firewall | On. Only the ports that the service needs | [Hardening](../../security/hardening/index.md#turn-on-the-firewall) |
| Packages | From approved sources only, with signatures checked | [Updates](../../operations/install-upgrade/index.md) |
| Logs | A copy goes to a central server | [Send logs](../../operations/procedures/index.md#send-logs-to-a-central-server) |

## SSH

Put your settings in `/etc/ssh/sshd_config.d/10-company.conf`. Then an update doesn't overwrite them.

```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
MaxAuthTries 4
AllowGroups <ssh_group>
```

```bash
sshd -t && systemctl reload sshd     # Ubuntu: systemctl reload ssh
sshd -T | grep -iE 'permitroot|passwordauth|kbdinter|allowgroups'
```

- **Keep your session open,** and test a new login in a second window
- With `AllowGroups`, everyone outside the group is locked out. Is your own account in it?
- For SSH settings, the **first** value counts. A file such as `01-...conf` or `10-a...conf` can win over yours. `sshd -T` shows what's really used
- Do you use a second factor that asks for a code? Then you need `KbdInteractiveAuthentication yes`

The old setting `Protocol 2` isn't needed. OpenSSH has only version 2 now.

## sudo

```text
%linux-admins  ALL=(ALL:ALL) ALL
%backup-team   ALL=(root) /usr/local/sbin/run-backup ""
```

- The first line gives full rights, and asks for the person's own password
- The second one allows a single script. `""` means: without any options. The script and its folder must belong to root
- **Avoid `NOPASSWD: ALL`.** Then a stolen SSH key is enough to become root
- Always edit with `visudo -f /etc/sudoers.d/<name>`. It finds mistakes before they lock you out

## Logs

With `rsyslog`, one `@` means UDP, and two mean TCP. **Neither one encrypts.** For TLS, you need [certificates and extra settings](https://www.rsyslog.com/doc/tutorials/tls.html).

Agree on how long logs are kept, on the server and centrally. Laws or your auditor may give a minimum.

## Settings for the Whole Server

Don't copy a long list of kernel settings from the internet. Start with a benchmark, such as CIS, and test it with your application. See [Compare with a benchmark](../../security/hardening/index.md#compare-with-a-benchmark).

Use a tool such as Ansible for all of this. Then every server is the same, and you can check it again later.

## Before It Goes Live

- [ ] The name works in both directions: `getent hosts <name>` and `getent hosts <ip_address>`
- [ ] `chronyc tracking` shows `Leap status : Normal`
- [ ] Root can't log in over SSH, and passwords don't work
- [ ] `getenforce` says `Enforcing`, or `aa-status` shows loaded profiles
- [ ] The firewall is on, also after a restart
- [ ] All updates are installed, and no restart is waiting
- [ ] A test message arrived at the central log server
- [ ] Monitoring shows the server, and a test alert reached a person
- [ ] A backup ran, **and a restore was tested**
- [ ] The owner is written down

## See also

- [Deploy](../../deploy/index.md)
- [Hardening](../../security/hardening/index.md)
- [Health checks](../../operations/health-checks/index.md)
