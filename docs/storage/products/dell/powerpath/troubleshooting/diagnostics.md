---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Find out if a PowerPath problem is in the server, the switch or the array, with commands that only read."
---
# PowerPath — Diagnostics

<div class="kb-summary">
Find out if the problem is in the server, the switch or the array. These commands only read.

*Applies to: PowerPath*
</div>

```d2
direction: down
a: "1. PowerPath: which paths?"
b: "2. Server: adapter port online?" {shape: diamond}
c: "3. Switch: both ends signed in?" {shape: diamond}
d: "4. Array: port up, disk shared?" {shape: diamond}
b1: "Cable, optic or adapter"
c1: "Switch port or zoning"
d1: "Array port or access"
s: "Dell Support" {shape: hexagon}
a -> b
b -> b1: "no"
b -> c: "yes"
c -> c1: "no"
c -> d: "yes"
d -> d1: "no"
d -> s: "yes"
```

!!! danger "`powermt restore` is a change, not a check"
    It tests paths and **changes their state**. If a working path fails its test, PowerPath **marks it dead**, and may mark other paths on the same adapter and port dead too. It also tries to bring back dead storage devices. If they died because of write errors, more writes could make the damage worse. It **doesn't bring back saved settings**.

    **Never run it automatically at startup.** Find and fix the cause first. Then use it only in an approved change, with Dell's guide for your version.

## Before you begin

- **Access:** use your own account, with `sudo` or Administrator rights only when you need them
- **Guide:** have Dell's PowerPath guide for your **exact** version and operating system
- **List:** have a trusted list of the devices and paths this server should have
- **Testing:** the commands match Dell's PowerPath guides, but **weren't run on a real system**. The older guides we checked cover Linux and versions 5.2 and 5.3, so check your own version

## 1. PowerPath

```bash
powermt version
powermt check_registration
powermt display
powermt display options
powermt display ports
powermt display dev=all
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

For each bad path, write down the disk ID, the adapter number (`###`) and the array port (`Interf.`). See [how to read the output](../operations/cli-reference.md#read-the-output).

If `powermt` itself fails, **don't restart PowerPath or load its driver**. Save the message and contact Dell Support.

## 2. Server

**Linux with Fibre Channel:** is the port online, and are the errors going up?

```bash
grep . /sys/class/fc_host/host*/port_name /sys/class/fc_host/host*/port_state
grep . /sys/class/fc_host/host*/statistics/link_failure_count
grep . /sys/class/fc_host/host*/statistics/invalid_crc_count
```

```text title="Expected output"
/sys/class/fc_host/host0/port_state:Online
```

**Linux with iSCSI:** are all the sessions there?

```bash
iscsiadm -m session
```

```text title="Expected output"
One line for each session. Compare them with your design.
```

**Linux messages:**

```bash
journalctl -k --since "2 hours ago"
lsmod | grep emcp
uname -r
```

```text title="Expected output"
Look for disk and link errors at the time of the problem. `lsmod` shows if the PowerPath modules are loaded.
```

**Windows:** run the same `powermt display` commands as Administrator. Then look at the disks and adapter ports:

```powershell
Get-Disk
Get-InitiatorPort
Get-WinEvent -LogName System -MaxEvents 200
```

## 3. Switch

Ask the SAN team to run these. The port numbers are examples.

| Check | Brocade | Cisco MDS |
|---|---|---|
| Is the port up, and does it have errors? | `portshow 4` and `porterrshow` | `show interface fc1/4` |
| Has the server signed in? | `nsshow` | `show flogi database` |
| Are both ends in the active zone? | `cfgactvshow` | `show zoneset active` |
| What happened, and when? | `errdump` | `show logging log` |

`nsshow` lists only what's signed in to **that** switch.

## 4. Array

Ask the storage team to check, without changing anything:

- Is the array port up?
- Does the array see the server's adapter?
- Is this disk ID still shared with this server?
- Did someone change something just before the problem started?

## Save it all for Dell Support

This only reads, and writes one private file:

```bash
#!/bin/bash
umask 077
f="$HOME/powerpath-$(hostname -s)-$(date +%Y%m%d-%H%M).txt"
bad=0
run() {
  echo "=== $*" >> "$f"
  "$@" >> "$f" 2>&1 || { echo "FAILED: $*" | tee -a "$f"; bad=1; }
}
run date
run uname -a
run powermt version
run powermt check_registration
run powermt display
run powermt display options
run powermt display ports
run powermt display dev=all
echo "Saved: $f"
exit $bad
```

```text title="Expected output"
Saved: /root/powerpath-server1-20261228-2100.txt
```

A `FAILED` line means that the check is missing, **not** that all is well.

!!! danger "Check for secrets before you share anything"
    Logs and command output can contain passwords, keys, customer data and details about your systems. Check **all** of it, get approval, and use only Dell's official upload. If you find a secret, **don't send the file. Contact the security team.**

## See also

- [Common issues](common-issues.md)
- [Escalation](escalation.md)
