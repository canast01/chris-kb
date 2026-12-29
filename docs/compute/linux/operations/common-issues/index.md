---
tags:
  - linux
  - operations
description: "Dated changes in RHEL and Ubuntu that can break something: support dates, SSH settings order, iptables, SHA-1 and Ubuntu SSH sockets."
---
# Linux — Known Issues

<div class="kb-summary">
Dated changes in Linux that can break something, and what to do about each one.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: right
a: "Read the list"
b: "Find the servers it affects"
c: "Test the fix"
d: "Plan the change"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle_brackets>` with your own value

Something broken right now? Go to [Common issues](../../troubleshooting/common-issues/index.md).

## Support Dates

| Version | Main support ends | Security fixes end |
|---|---|---|
| RHEL 8 | Ended 31 May 2024 | 31 May 2029 |
| RHEL 9 | **31 May 2027** | 31 May 2032 |
| RHEL 10 | 31 May 2030 | 31 May 2035 |
| Ubuntu 22.04 LTS | **May 2027** | May 2032, with Ubuntu Pro |
| Ubuntu 24.04 LTS | May 2029 | May 2034, with Ubuntu Pro |
| Ubuntu 26.04 LTS | May 2031 | May 2036, with Ubuntu Pro |

RHEL 7 ended on 30 June 2024, and Ubuntu 20.04 in May 2025. Both now need a paid or Pro plan to get fixes. Dates can change, so check [Red Hat](https://access.redhat.com/support/policy/updates/errata) and [Ubuntu](https://ubuntu.com/about/release-cycle).

For the steps, see [Install and upgrade](../install-upgrade/index.md).

## An SSH Setting Is Ignored

**Affects:** RHEL 9 and later, and Ubuntu.

SSH uses the **first** value it finds. Files in `/etc/ssh/sshd_config.d/` are read before most of the main file, in alphabetical order. So a line at the end of `sshd_config`, or in a file called `99-…`, can lose.

See what SSH really uses:

```bash
sshd -T | grep -i <setting>
grep -ri <setting> /etc/ssh/sshd_config /etc/ssh/sshd_config.d/
```

**Fix:** put your settings in a file that sorts first, such as `/etc/ssh/sshd_config.d/00-local.conf`. See [Authentication](../../security/authentication/index.md).

## A New SSH Port Doesn't Work on Ubuntu

**Affects:** Ubuntu 24.04 and later.

`ssh.socket` listens for SSH, and gets the port when systemd reloads. Changing the setting and reloading SSH isn't enough:

```bash
sshd -t && systemctl daemon-reload && systemctl restart ssh.socket
ss -tlnp | grep ssh
```

Keep a session open, and open the new port in the firewall first.

## Old Systems Can't Connect

**Affects:** RHEL 9 and later.

RHEL 9 doesn't allow TLS older than 1.2. Its default policy also refuses SHA-1 signatures, so old certificates and old SSH clients may fail.

**Fix:** update the old system. The `LEGACY` policy weakens **every** service on the server, so use it only for a short time and with approval. See [Encryption](../../security/encryption/index.md).

## Undoing an Update Fails

`dnf history undo` tries to put older packages back. Red Hat [doesn't support that](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/managing_software_with_the_dnf_tool/index) for system packages, above all the kernel, glibc and SELinux ones. It also fails if the old package is gone from the repository.

**Fix:** take a snapshot or a backup before you update. For a bad kernel, [start the older one](../install-upgrade/index.md#go-back-to-the-older-kernel).

## Verify

- Every server runs a version that still gets security fixes
- Servers that reach a date in the next 12 months have an upgrade plan

## See also

- [Install and upgrade](../install-upgrade/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
- [Health checks](../health-checks/index.md)
