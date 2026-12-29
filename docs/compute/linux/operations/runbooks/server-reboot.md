---
tags:
  - linux
  - operations
description: "Restart a Linux server safely: checks before, the restart itself, checks after, and what to do if the server does not come back."
---
# Server Reboot Runbook

<div class="kb-summary">
Restart a Linux server safely, with checks before and after.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
a: "Check before"
b: "Restart"
q: "Is it back?" {shape: diamond}
c: "Check after"
d: "Use the console"
a -> b -> q
q -> c: "Yes"
q -> d: "No, after 10 minutes"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`, and **working console access**. Test it before you start
- **Changes:** get approval, agree on a time, and tell the users
- **Names:** replace anything in `<angle_brackets>` with your own value

## 1. Check Before

```bash
who
systemctl --failed
uptime
findmnt --verify
df -h /boot
```

- **`findmnt --verify`** finds mistakes in `/etc/fstab`. A wrong line there can stop the server from starting
- If a service has already failed, write it down. Otherwise it looks as if the restart broke it
- Is it part of a **cluster**? Move the work to another node first, and restart one node at a time
- Is there a recent backup?

Save what's running, so that you can compare later:

```bash
systemctl list-units --type=service --state=running --no-legend --plain | awk '{print $1}' | sort > /root/before.txt
```

## 2. Restart

Stop the application first, if its owner says so. Then:

```bash
shutdown -r +5 "Restart for maintenance. Please save your work"
```

Changed your mind? `shutdown -c` cancels it.

Don't use `reboot -f` or the power button unless the server is stuck. They don't let programs save their data.

## 3. Check After

```bash
uptime
uname -r
systemctl --failed
journalctl -b -p err --no-pager | tail -30
systemctl list-units --type=service --state=running --no-legend --plain | awk '{print $1}' | sort | diff /root/before.txt -
```

The last command shows services that ran before but not now (`<`), and the other way round (`>`). A service that ran before but not now may only have been started by hand. Turn it on for every start with `systemctl enable --now <service>`.

## If It Doesn't Come Back

Physical servers can take 10 minutes or more to start. After that, open the console:

| You see | What to do |
|---|---|
| "You are in emergency mode" | Often a bad line in `/etc/fstab`. Log in as root, put `#` in front of the line, and restart |
| A kernel panic | Restart, and choose the older kernel in the boot menu |
| A login prompt, but no network | Check `ip -br address`, and the network settings |
| Nothing at all | Check the power and the hardware, or the virtual machine's host |

If you can't fix it in the agreed time, restore the snapshot or the backup.

## Verify

- The server runs the kernel you expected
- No new failed services
- The application's owner has tested it
- Monitoring is green, and the users know it's done

## See also

- [Install and upgrade](../install-upgrade/index.md)
- [Service restart](service-restart.md)
- [Escalation](../../troubleshooting/escalation/index.md)
