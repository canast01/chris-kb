---
title: NTP
tags:
  - networking
description: "NTP explained: a time plan for servers, Active Directory, ESXi and network devices, with the first commands and the usual mistakes."
---

# NTP

<div class="kb-summary">
NTP keeps all clocks the same. Kerberos sign-ins fail at a difference of 5 minutes, and logs from several systems are useless if their clocks differ by even a few seconds.

*Applies to: Linux with chrony · Windows Server 2019 to 2025 · VMware ESXi 8 · network devices*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="sources/"><strong>Sources</strong><span>How many servers, and how to set them.</span></a>
<a class="kb-card" href="sync-state/"><strong>Sync state</strong><span>Read the output of chrony and Windows.</span></a>
<a class="kb-card" href="drift/"><strong>Drift</strong><span>Why clocks run wrong, above all in VMs.</span></a>
<a class="kb-card" href="firewalls/"><strong>Firewalls</strong><span>UDP 123, and rules that block by mistake.</span></a>
<a class="kb-card" href="validation/"><strong>Validation</strong><span>Check one system or a hundred.</span></a>
</div>

## In one picture

```d2
direction: down

ext: "External time\nGPS receiver or public servers"
core: "Your time servers\nthree or four"
pdc: "Domain controller with\nthe PDC emulator role"
dcs: "Other domain controllers"
win: "Windows servers\nand clients"
lin: "Linux servers"
esx: "ESXi hosts, vCenter"
net: "Switches, storage"

ext -> core
core -> pdc
core -> lin
core -> esx
core -> net
pdc -> dcs
dcs -> win
```


## Terms

| Term | Meaning |
|---|---|
| Stratum | Steps from the reference clock. 1 is right next to it, 15 is the highest usable value, and 16 means "not synchronized" |
| Offset | Difference between your clock and the source |
| Slew | Correct slowly, by running a little faster or slower |
| Step | Correct at once, with a jump |

## Rules

1. **All systems use the same time servers**, directly or through the domain.
2. **Three sources or more.** With two that disagree, nobody knows which one is right.
3. **One method for each system.** A VM takes its time from NTP or from its host, never from both.
4. **Domain members take the time from the domain.** Don't set other servers on them.
5. **Set UTC on servers.** The time zone is only for display and doesn't change the synchronization.
6. **Monitor the offset.** A clock fails silently.

## Everyday commands

| System | State | Sources |
|---|---|---|
| Linux with chrony | `chronyc tracking` | `chronyc sources -v` |
| Linux with systemd-timesyncd | `timedatectl` | `timedatectl show-timesync` |
| Windows | `w32tm /query /status` | `w32tm /query /source` |
| ESXi | `esxcli system ntp get` | `ntpq -p` |
| Cisco IOS XE | `show ntp status` | `show ntp associations` |

!!! danger "Don't let the time jump on a running database"
    `chronyc makestep` and `w32tm /resync` can move the clock backwards. Databases, clusters and schedulers may stop or run jobs twice. If the difference is large, stop these services first, or let the clock correct itself slowly.

## Sources

- [chrony FAQ](https://chrony-project.org/faq.html)
- [Microsoft: Windows Time service](https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-top)
- [RFC 8633: NTP best practices](https://www.rfc-editor.org/rfc/rfc8633)
