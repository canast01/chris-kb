---
tags:
  - dell
  - powerpath
  - security
description: "PowerPath access control: why root decides, a safe sudo rule for monitoring, and how to see who changed something."
---
# PowerPath — Access Control

<div class="kb-summary">
PowerPath has no roles. The host decides who may use it.

*Applies to: PowerPath 7.x, and the PowerPath Management Appliance (PPMA)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
u: "Monitoring\naccount"
s: "sudo: only\nthese commands"
r: "root or\nadministrator"
p: "powermt"
u -> s -> p: "look"
r -> p: "look and change"
```

## Before you begin

- Test the sudo rule on one host first
- Keep a second root session open while you change sudo

## Who can do what

| Who | Can |
|---|---|
| root (Linux) or administrator (Windows) | Everything, including changes that stop I/O |
| Monitoring account | Only the commands that you allow with `sudo` |
| Everyone else | Should have no access |

**So the list of root users is also the list of PowerPath administrators.** Review it.

## A sudo rule for monitoring

1. Find where the command is: `command -v powermt`
2. Open a new file safely with `visudo`, which checks it for mistakes:

```bash
sudo visudo -f /etc/sudoers.d/powerpath-monitoring
```

3. Allow only full commands that show something. Use your own path:

```text
svc-monitoring ALL=(root) NOPASSWD: /sbin/powermt display dev=all, /sbin/powermt check_registration
```

!!! danger "No star in this rule"
    `powermt *` would also allow `powermt remove` and `powermt set`. Write out every command.

## Who changed something?

PowerPath has no list of who did what. Use the host's own logs:

| System | Where |
|---|---|
| Linux | `journalctl _COMM=sudo` shows who used sudo. Path events are in the kernel log: `journalctl -k` |
| Windows | Event Viewer, *System* log |
| AIX | `errpt` |

Send these logs to a central server, so that they can't be changed on the host.

## Verify

As the monitoring account:

```bash
sudo -n powermt display dev=all      # works
sudo -n powermt save                 # must be refused
```

## See also

- [Authentication](authentication.md)
- [Hardening](hardening.md)
