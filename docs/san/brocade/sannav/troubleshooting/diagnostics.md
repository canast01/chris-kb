---
tags:
  - san
  - troubleshooting
search:
  boost: 1.5
description: "Check SANnav with its own troubleshooting menu: status, disk space, SNMP, Syslog, telemetry and support files."
---
# Brocade SANnav — Diagnostics

<div class="kb-summary">
Check SANnav with its own menu: status, disk space, alerts, performance data and support files.

*Applies to: Brocade SANnav Management Portal 3.0*
</div>

```d2
direction: down
a: "1. Server space and memory"
b: "2. SANnav status"
c: "3. Ports and switch access"
d: "4. SNMP, Syslog and Telemetry tests"
q: "Did a test fail?" {shape: diamond}
fix: "Fix what it names, test again"
sup: "Collect support files"
a -> b -> c -> d -> q
q -> fix: "Yes"
q -> sup: "No"
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.0 and 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a SANnav login, and the `sannavmgr` account on the server
- **Gather first:** the time it started, the switches affected, and any change to passwords, certificates, firewalls or versions
- **Good to know:** SANnav manages the switches. **If it's down, storage traffic normally keeps going**

## Step 1: The Server

```bash
df -h
free -h
uptime
timedatectl
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

A full disk can stop SANnav. **Don't delete its files yourself**, because the database is there too.

## Step 2: SANnav Status

As `sannavmgr`, start the SANnav menu and choose **8) Monitor and Troubleshoot SANnav**. In 3.0.0, the menu command also needs an option, so follow the guide for your version:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

| Choice | What it does |
|---|---|
| **2** | Shows SANnav's status |
| **4** | Shows disk use |
| **5** | Shows the license |
| **7** | Tests SNMP and Syslog |
| **8** | Tests Telemetry, the performance data |
| **10** | Collects support files |

The menu before this one can also **stop, restart and uninstall** SANnav. Read each choice before you press Enter.

## Step 3: Ports and Switch Access

```bash
ss -tuln
nc -zv <switch-ip> 443
ping -c 5 <switch-ip>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Compare the open ports with [SANnav ports](../architecture/ports.md). The delay to each switch must be 100 ms or less.

!!! warning "Don't put passwords in commands"
    Some guides test a switch with `curl -k` and a password. **Don't.** The password can be seen by others on the server, and `-k` skips the check that it's really your switch.

## Step 4: Alerts and Performance Data

Use choice **7** for missing alerts, and **8** for empty charts. Each test shows PASS or FAIL, and the screen says where the report was saved. Fix what failed, then run it again. See [Common Issues](common-issues.md).

## Step 5: Support Files

Collect these **as soon as the problem happens**. See [Escalation](escalation.md).

## Verify resolution

- SANnav's status is good, and every test shows PASS
- The switches show as reachable
- New alerts and new chart data arrive

## See also

- [SANnav — Common Issues](common-issues.md)
- [SANnav — Escalation](escalation.md)
- [SANnav — Health Checks](../operations/health-checks.md)
