---
tags:
  - networking
description: "Read the NTP state correctly: chronyc tracking and sources, timedatectl, w32tm and Cisco output, and what each state means."
---
# NTP Sync State

<div class="kb-summary">
Two questions decide: is there a selected source, and how large is the offset? Everything else helps you find the reason.

*Applies to: Linux with chrony or systemd-timesyncd · Windows · network devices*
</div>

```d2
direction: down

r: "Is there a selected\nsource?" {shape: diamond}
n: "Do sources answer?\n(Reach above 0)" {shape: diamond}
f: "Firewall, name\nor server down"
u: "Sources disagree, or\naren't synchronized themselves"
o: "Is the offset small?" {shape: diamond}
c: "Being corrected,\nor the clock runs badly"
ok: "Healthy"

r -> n: "No"
n -> f: "No"
n -> u: "Yes"
r -> o: "Yes"
o -> c: "No"
o -> ok: "Yes"
```

## Linux: chrony

```bash
chronyc tracking
```

| Line | Healthy | Meaning |
|---|---|---|
| `Reference ID` | Name or address of a source | `00000000` or `7F7F0101` means no source, or its own clock |
| `Stratum` | 2 to 5 | Steps from the reference clock |
| `System time` | Far below 0.1 seconds | The offset that's still being corrected |
| `Leap status` | `Normal` | `Not synchronised` means no usable source |

```bash
chronyc sources -v
```

The first character is the type (`^` is a server). The second is the state:

| State | Meaning |
|---|---|
| `*` | Selected, the best one now |
| `+` | Good, and used together with it |
| `-` | Good, but not used at the moment. That's normal |
| `?` | Not usable: no answer, not synchronized itself, or too few answers so far |
| `x` | Its time doesn't fit the others |
| `~` | Its time varies too much |

**Reach** shows the last eight requests. `377` means that all eight were answered, and `0` means none. In the first minutes after a start, it's lower. `chronyc selectdata` explains why a source isn't selected.

## Linux: systemd-timesyncd

```bash
timedatectl
timedatectl show-timesync --property=ServerName --property=NTPMessage
```

Look for `System clock synchronized: yes`. This service only follows **one** source and doesn't compare. That's enough for a small VM, but use chrony on servers.

## Windows

```powershell
w32tm /query /status /verbose
w32tm /query /source
w32tm /query /peers
```

| `Source` shows | Meaning |
|---|---|
| Name of a domain controller | Right for a domain member |
| Name of a time server | Right for the PDC emulator |
| `Local CMOS Clock` or `Free-running System Clock` | No source. The clock runs on its own |
| `VM IC Time Synchronization Provider` | Time from the Hyper-V host. Wrong for the PDC emulator |

Compare it with another server, without changing anything:

```powershell
w32tm /stripchart /computer:dc01.corp.example.com /samples:5 /dataonly
w32tm /monitor
```

`/monitor` compares all domain controllers.

## Network devices

```text
show ntp status            ! "Clock is synchronized, stratum 3"
show ntp associations      ! * marks the selected source
```

## Correct it now

Only if a jump does no harm on this system:

```bash
sudo chronyc makestep
```

```powershell
w32tm /resync /rediscover
```

## Sources

- [chronyc(1)](https://chrony-project.org/doc/latest/chronyc.html)
- [Microsoft: Windows Time service tools](https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-tools-and-settings)

## See also

- [Sources](../sources/index.md)
- [Validation](../validation/index.md)
