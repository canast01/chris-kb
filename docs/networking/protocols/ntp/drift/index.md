---
tags:
  - networking
description: "Clock drift explained: how much is normal, why virtual machines lose time, who should set the clock in a VM, and limits against large jumps."
---
# NTP Drift

<div class="kb-summary">
Every clock runs a little fast or slow. NTP measures that and corrects it all the time. It only becomes a problem if NTP stops, or if two programs correct the same clock.

*Applies to: Linux with chrony · Windows Server · virtual machines on ESXi and Hyper-V*
</div>

```d2
direction: right

hw: "Hardware clock\nruns 12 ppm fast"
ch: "chrony measures\nand corrects"
ok: "Exact time"
st: "NTP stops"
w: "1 second wrong\nafter one day"

hw -> ch -> ok
hw -> st -> w
```

## How much is that?

Drift is measured in ppm (parts per million).

| Drift | Error in a day without NTP |
|---|---|
| 1 ppm | 0.09 seconds |
| 12 ppm | 1 second |
| 100 ppm | 8.6 seconds |

Up to about 100 ppm is normal for a server. What matters is whether the value is **stable**.

```bash
chronyc tracking | grep -E 'Frequency|Skew'
chronyc sourcestats
```

| Line | Meaning |
|---|---|
| `Frequency` | How much the clock runs fast or slow |
| `Skew` | How uncertain this value is. A large one means unstable sources or a disturbed VM |

chrony stores the value in `/var/lib/chrony/drift`, so it's exact again soon after a restart. If you clone a server, delete this file in the copy.

## Virtual machines

The clock of a VM stops while the VM is paused: for a suspend, a snapshot with memory, or a long moment during vMotion.

**One method only.** The recommendation for servers is NTP in the guest, and no permanent synchronization with the host:

```bash
# In a Linux guest with VMware Tools
vmware-toolbox-cmd timesync status
sudo vmware-toolbox-cmd timesync disable
```

In Windows, the same tool is `VMwareToolboxCmd.exe` in the folder of VMware Tools.

!!! warning "The host can still set the time once"
    Even with this turned off, VMware Tools sets the clock after certain events, such as resuming or going back to a snapshot. So **every ESXi host needs the right time too**. A host with a wrong clock can move a domain controller to another year.

    For domain controllers, turn it off completely: **Edit Settings > VM Options > VMware Tools**, both options for time synchronization.

On Hyper-V, remove the check mark for **Time synchronization** in the integration services of virtual domain controllers.

## Limits against large jumps on Windows

`MaxPosPhaseCorrection` and `MaxNegPhaseCorrection` say how large a correction Windows accepts:

| Computer | Default |
|---|---|
| Domain controller | 172,800 seconds (48 hours) |
| Member server | No limit |
| Computer without a domain | 54,000 seconds (15 hours) |

```powershell
Get-ItemProperty HKLM:\SYSTEM\CurrentControlSet\Services\W32Time\Config |
  Select-Object MaxPosPhaseCorrection, MaxNegPhaseCorrection, UtilizeSslTimeData
```

A limit protects you from a source that suddenly gives a wrong year. But a computer that's further off doesn't correct itself any more, and you have to set it by hand.

`UtilizeSslTimeData` lets Windows guess the time from TLS connections. In rare cases, this gave completely wrong times. On domain controllers with good time sources, set it to `0`.

## A clock that doesn't get stable

1. Look for a second program: VMware Tools, `systemd-timesyncd`, or `ntpd` next to chrony.
2. Look at the host: a CPU that's overloaded disturbs the clock of its VMs.
3. On hardware: is the battery empty? Then the clock is wrong after each time without power.

## Sources

- [chronyc(1): tracking](https://chrony-project.org/doc/latest/chronyc.html)
- [Microsoft: Time service and large offsets](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/configure-w32ime-against-huge-time-offset)

## See also

- [Sync state](../sync-state/index.md)
- [Sources](../sources/index.md)
