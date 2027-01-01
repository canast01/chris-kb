---
tags:
  - operations
  - security
description: "Put events from many systems on one timeline to find what happened first, with commands for each system."
---
# Event Correlation

<div class="kb-summary">
Several systems show errors at the same time? Put all events on one timeline. The first unusual one is often the cause.

*Applies to: Linux, Windows, VMware, NetApp, Cisco and Brocade*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

a: "Collect the logs\nof all systems"
b: "Bring them to\none time zone"
c: "Sort by time"
d: "Find the first\nunusual event"
e: "Does it explain\nthe later ones?"
f: "Likely cause:\nprove it"
a -> b -> c -> d -> e
e -> f: "yes"
e -> d: "no"
```

## Before you begin

- **Access:** permission to read logs. You don't need to change anything
- **Is it an attack?** Then stop here, and follow [Incident Handling](../../incident-handling/index.md). Copy logs before anyone restarts a system
- **Time window:** when was the first complaint? Start 30 minutes earlier

## 1. Check the Clocks

A clock that's 3 minutes wrong turns cause and effect around.

| System | Command |
|---|---|
| Linux | `timedatectl` and `chronyc tracking` |
| Windows | `w32tm /query /status` |
| ESXi | `esxcli system time get` |
| ONTAP | `cluster date show` |
| Cisco | `show clock` |

Write down the difference for each system. ESXi writes its logs in **UTC**. Many others use local time.

## 2. Collect the Logs

| System | Command |
|---|---|
| Linux | `journalctl --utc --since '<date> 08:00' --until '<date> 10:00' -p warning` |
| Windows | See below |
| ESXi | `/var/run/log/vmkernel.log` and `vobd.log` |
| vCenter | *Monitor → Events* on the object |
| ONTAP | `event log show -severity <=ERROR` |
| Cisco NX-OS | `show logging last 200` |
| Brocade | `errdump` |

```powershell
$from = Get-Date '2026-12-01 08:00'
Get-WinEvent -FilterHashtable @{ LogName = 'System', 'Application'; Level = 1, 2, 3; StartTime = $from; EndTime = $from.AddHours(2) } |
    Sort-Object TimeCreated |
    Select-Object @{ N = 'UTC'; E = { $_.TimeCreated.ToUniversalTime().ToString('s') } }, ProviderName, Id, Message
```

A central log server makes this much easier. You then search all systems at once.

## 3. Make the Timeline

One line for each event. Also add changes, restarts and jobs:

| Time (UTC) | System | Event | Source |
|---|---|---|---|
| 08:01:10 | Switch A | Port 12 down | Log |
| 08:01:12 | ESXi 3 | Path to storage lost | `vobd.log` |
| 08:02:40 | Database | Write took 30 seconds | Application log |
| 08:05:00 | Users | "It's slow" | Service desk |

Here, the switch port comes first and explains the rest.

## 4. Find the Cause

1. Take the **first** unusual event. Does it explain all later ones?
2. What do the broken systems have in common, and what do the healthy ones **not** have? It may be a switch, a storage system, a domain controller or an update.
3. Look at the change calendar for the hours before.
4. Prove it. "At the same time" isn't a proof. Look for a log line that connects the two, or test it.

## Know What Depends on What

For each important service, write this down **before** something breaks:

```text
Service:      Shop
Servers:      app01, app02 (cluster CL-PROD)
Database:     db01, on volume shop_data
Storage path: switch A port 12, switch B port 12
Needs:        DNS, domain controllers dc01 and dc02, load balancer
Owner:        <team>, <phone>
```

## Verify

- [ ] All events are on **one** timeline, in the same time zone
- [ ] The cause came first, and it explains **all** of them
- [ ] You have a proof, not only the same time
- [ ] The timeline is saved with the ticket

## See also

- [Security Operations — Log Retention](../log-retention/index.md)
- [Security Operations — Runbooks](../runbooks/index.md)
- [Collect evidence in VMware](../../../virtualization/vmware/operations/runbooks/evidence-collection.md)
