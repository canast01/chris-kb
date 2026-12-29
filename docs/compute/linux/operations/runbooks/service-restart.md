---
tags:
  - linux
  - operations
description: "Restart a Linux service safely: find out why it failed, check its settings, reload or restart it, and prove that it works."
---
# Service Restart Runbook

<div class="kb-summary">
Find out why a service failed, restart it safely, and prove that it works.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Read the log"
b: "Check the settings"
q: "Settings OK?" {shape: diamond}
c: "Reload or restart"
d: "Fix them first"
e: "Test the application"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
d -> b: "Check again"
c -> e
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** a restart can disconnect users. Ask the owner first, unless the service is already down
- **Names:** replace anything in `<angle_brackets>` with your own value

## 1. Read the Log First

A restart can hide the cause.

```bash
systemctl status <service>
journalctl -u <service> -n 100 --no-pager
```

What else depends on it?

```bash
systemctl list-dependencies --reverse <service>
```

## 2. Check the Settings

If the settings are wrong, a running service won't come back after a restart. Many programs can check them:

| Service | Check |
|---|---|
| SSH | `sshd -t` |
| nginx | `nginx -t` |
| Apache | `apachectl configtest` |
| HAProxy | `haproxy -c -f /etc/haproxy/haproxy.cfg` |
| rsyslog | `rsyslogd -N1` |
| Samba | `testparm -s` |

If the check fails, **don't restart**. Fix the settings first.

## 3. Reload or Restart

Reload reads the new settings and usually keeps the connections:

```bash
systemctl reload <service>
```

If the service can't reload, or that didn't help:

```bash
systemctl restart <service>
```

For **databases**, follow the product's own page. A database can take minutes to stop, and stopping it by force means a longer repair at the next start.

## 4. If It Doesn't Start

| The log says | Likely cause |
|---|---|
| `Address already in use` | Another program has the port. Find it with `ss -tlnp` |
| `Permission denied` | File permissions, or SELinux. See [Fix an SELinux denial](../../security/access-control/index.md#fix-an-selinux-denial) |
| `No space left on device` | [Clean up the disk](disk-space-cleanup.md) |
| `Start request repeated too quickly` | It failed several times in a row. Fix the cause, then run `systemctl reset-failed <service>` and start it again |
| `Unit <service> is masked` | Someone blocked it on purpose. Ask why before you `unmask` it |

Did the settings change? Put back the last version that worked, check it, and start again.

## Verify

```bash
systemctl is-active <service>
journalctl -u <service> --since "5 minutes ago" --no-pager
ss -tlnp
```

- It says `active`, and still does after five minutes
- It listens on the right port
- The application works for a real user

`active` alone isn't enough: a service can run and still not answer.

## See also

- [Server reboot](server-reboot.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
- [Add your own service](../procedures/index.md#add-your-own-service)
