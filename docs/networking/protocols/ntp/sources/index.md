---
tags:
  - networking
description: "Set NTP sources on Linux, Windows domains, ESXi and network devices: how many, which ones, and how the PDC emulator fits in."
---
# NTP Sources

<div class="kb-summary">
Use at least three sources, better four, and the same ones for all systems. In a Windows domain, only the PDC emulator gets them. All others follow the domain.

*Applies to: Linux with chrony · Windows Server 2019 to 2025 · VMware ESXi 8*
</div>

```d2
direction: right

a: "Source A: 10:00:00"
b: "Source B: 10:00:00"
c: "Source C: 10:00:00"
d: "Source D: 10:07:00"
s: "chrony compares"
ok: "A, B and C agree:\nused"
x: "D is alone:\nignored (x)"

a -> s
b -> s
c -> s
d -> s
s -> ok
s -> x
```

## How many?

| Sources | What happens if one is wrong |
|---|---|
| 1 | You follow it, and don't notice |
| 2 | Nobody knows which one is right |
| 3 | The wrong one is outvoted |
| 4 or more | Still safe if one more is down |

Public choices are the pool (`2.pool.ntp.org`) or the time service of your cloud provider. For more than a few servers, run your own time servers and let only those ask outside.

!!! warning "Don't mix services that treat leap seconds differently"
    Google and some cloud services spread a leap second over many hours. Normal servers don't. If you mix both, sources disagree on such a day.

## Linux with chrony

The file is `/etc/chrony.conf` on RHEL and `/etc/chrony/chrony.conf` on Ubuntu.

```text
server ntp1.example.com iburst
server ntp2.example.com iburst
server ntp3.example.com iburst
driftfile /var/lib/chrony/drift
makestep 1.0 3
rtcsync
```

| Setting | Meaning |
|---|---|
| `iburst` | Several quick requests at the start, so the first sync is fast |
| `makestep 1.0 3` | A jump is only allowed in the first three updates, and only if the difference is over 1 second |
| `rtcsync` | Copies the time to the hardware clock |

```bash
sudo systemctl restart chronyd        # Ubuntu: chrony
chronyc sources -v
```

`chronyc reload sources` doesn't read this file again. It only reads `*.sources` files in the folder of the `sourcedir` line.

Before you use a server, test it. This doesn't change your clock:

```bash
sudo chronyd -Q 'server ntp1.example.com iburst'
```

### Your own time server

Add the networks that may ask it:

```text
allow 10.0.0.0/8
local stratum 10 orphan
```

`local` lets a group of time servers go on if the internet is down. Set it **only** on your time servers. On a normal client, it hides the fact that the clock isn't synchronized.

## Windows domain

```powershell
# Which server has the role?
netdom query fsmo

# Only on the PDC emulator of the forest's root domain
w32tm /config /manualpeerlist:"ntp1.example.com,0x8 ntp2.example.com,0x8 ntp3.example.com,0x8" /syncfromflags:manual /reliable:yes /update
Restart-Service w32time
w32tm /resync /rediscover
w32tm /query /source
```

All other domain members, other domain controllers included:

```powershell
w32tm /config /syncfromflags:domhier /reliable:no /update
Restart-Service w32time
```

When you move the role to another server, set both of them again. The better way is a Group Policy with a filter for the PDC emulator, because then the new one gets the setting by itself.

## VMware ESXi

```bash
esxcli system ntp set --server=ntp1.example.com --server=ntp2.example.com --server=ntp3.example.com --enabled=true
esxcli system ntp get
ntpq -p
```

In the vSphere Client it's under **Host > Configure > System > Time Configuration**.

## Network devices

```text
! Cisco IOS XE
ntp server 10.0.0.11 prefer
ntp server 10.0.0.12
ntp server 10.0.0.13
```

Use addresses here if the device can't resolve names at start.

## Sources

- [chrony.conf(5)](https://chrony-project.org/doc/latest/chrony.conf.html)
- [chrony FAQ: minimum configuration](https://chrony-project.org/faq.html)
- [Microsoft: Configure the root PDC with a time source](https://learn.microsoft.com/en-us/services-hub/health/remediation-steps-ad/configure-the-root-pdc-with-an-authoritative-time-source-and-avoid-widespread-time-skew)

## See also

- [Sync state](../sync-state/index.md)
- [Firewalls](../firewalls/index.md)
