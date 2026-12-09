---
tags:
  - dell
  - operations
description: "Daily and pre/post-change health checks for Dell Unity storage systems."
---
# Unity — Health Checks

<div class="kb-summary">
Daily and pre/post-change health checks for Dell Unity storage systems.

*Applies to: Unity XT*
</div>

## Before you begin

Commands, fields and values come from Dell's **Unity Unisphere CLI User Guide** (version 5.5.5, Rev. A19, September
2026). The routine, the order and the thresholds you compare against are general advice. Nothing here was run on a real
array.

- **Access:** a Unisphere account with the **Operator** role (view only) is enough. Don't use an administrator account
  for routine checks
- **Connection:** replace `<switches>` with your approved connection options, **including `-d <array>`**. See
  [CLI Reference](cli-reference.md#connect-safely). Don't put a password on the command line
- **Changes:** these checks only show information. Fixing a problem is a change: use an approved change window
- **Logging:** save the output in the change record or the daily log

!!! warning "A blank or failed result isn't a pass"
    If a command returns an error or no output, **treat the check as failed** and look in Unisphere. Don't assume the
    array is healthy.

## Run This Routine

![Daily Checks](../../../../../assets/storage-dell-unity-hc-daily-checks.svg)

```text
uemcli <switches> /sys/general show -detail                # 1. system health state
uemcli <switches> /event/alert/hist show                   # 2. active alerts (the default shows only active ones)
uemcli <switches> /env/sp show                             # 3. storage processors spa and spb
uemcli <switches> /env/disk show                           # 4. drives
uemcli <switches> /stor/config/pool show -detail           # 5. pools: space and health
uemcli <switches> /stor/prov/luns/lun show                 # 6. LUNs
uemcli <switches> /stor/prov/fs show                       # 7. file systems
uemcli <switches> /prot/rep/session show                   # 8. replication sessions
uemcli <switches> /env/ps show                             # 9. power supplies
uemcli <switches> /env/fan show                            #    fans
uemcli <switches> /env/bat show                            #    batteries
```

`/env/ps`, `/env/fan` and `/env/bat` exist only on physical arrays, not on UnityVSA.

## What Healthy Looks Like

Every object above has a **Health state** line. Anything other than **OK (5)** needs a look.

| Health state | Meaning (Dell's guide) | What to do |
|---|---|---|
| OK (5) | Working correctly | Nothing |
| OK BUT (7) | Working correctly, but there could be a problem | Read **Health details** and record it |
| Degraded/Warning (10) | Working, but performance may not be optimum | Investigate today |
| Minor failure (15) | Performance degraded | Plan a fix |
| Major failure (20) | Some or all functions may not be working | Escalate now |
| Critical failure (25) | Failed; data loss has happened | Escalate now; contact Dell Support |
| Non-recoverable error (30) | Completely failed | Escalate now; contact Dell Support |
| Unknown (0) | Status is unknown | Check in Unisphere; treat as failed until you know |

| Check | Field to read | Healthy |
|---|---|---|
| System | `Health state` in `/sys/general show -detail` | OK (5) |
| Alerts | `Severity`, `State`, `Acknowledged` in `/event/alert/hist show` | No active `critical` or `error` alerts you don't already know about |
| Storage processors | `Mode` and `Health state` for **spa and spb** in `/env/sp show` | Both `Mode = Normal`, both OK (5) |
| Drives | `Health state` in `/env/disk show` | All OK (5) |
| Pools | `Subscription percent`, `Remaining space`, `Alert threshold`, `Rebalancing`, `Health state` | Used space below the pool's own **Alert threshold**; OK (5) |
| LUNs and file systems | `Health state` | All OK (5) |
| Replication | `Health state`, `Sync State`, `Time of last sync` in `/prot/rep/session show` | OK (5); last sync within the RPO |

Check the storage processors. The output below is Dell's own example from the guide (first SP):

```bash
uemcli <switches> /env/sp show
```

```text
1:         ID             = spa
           Name           = SP A
           Mode           = Normal
           Health state   = OK (5)
           Health details = "The component is operating normally. No action is required."
```

Example from Dell's guide (`/stor/config/pool show -detail`, selected lines):

```text
1:    ID                    = pool_13
      Total space           = 3815810007040 (3.4T)
      Remaining space       = 2777770098688 (2.5T)
      Subscription percent  = 31%
      Alert threshold       = 70%
      Rebalancing           = no
      Health state          = OK (5)
```

### Alerts

![Alerts and Events](../../../../../assets/storage-dell-unity-hc-alerts-and-events.svg)

```text
uemcli <switches> /event/alert/hist show -severity error           # active alerts of severity error and worse
uemcli <switches> /event/alert/hist show -state Active_Manual      # active alerts that someone must mark inactive
uemcli <switches> /event/alert/hist show -acknowledged no          # active alerts nobody has acknowledged
```

`-severity` is the **lowest** severity to show (`critical`, `error`, `warning`, `notice` or `info`). Without `-state`,
only active alerts are shown; `-state All` shows resolved ones too. A command shows up to 100 records. Acknowledging
or deactivating an alert changes the alert record: do it only after the cause is understood.

### Replication

![Replication Sessions](../../../../../assets/storage-dell-unity-hc-replication-sessions.svg)

For **asynchronous** sessions, `Sync State` is `idle`, `manual` or `auto syncing`. For **synchronous** sessions it is
`in sync` when the destination is an exact copy; `out of sync`, `inconsistent` or `unknown` need a look. A
**Degraded/Warning** health state can mean the session was paused or has failed over. **Don't pause, resume, fail over
or fail back a session to "fix" a check.** Find the cause with the storage team first.

### `-filter` picks columns, not rows

![System Status Commands](../../../../../assets/storage-dell-unity-hc-system-status-commands.svg)

`-filter` only chooses **which attributes** to show, for example
`uemcli <switches> /env/disk show -filter "ID,Health state"`. It **doesn't** select rows, so you can't use it to
show only unhealthy objects. Read the Health state of every row instead. Add `-output csv` to make the
output easier to check in a script.

## Before a Change

Run the routine above, record the results, and stop if any of these are true:

- Any Health state is not OK (5), and the change isn't the fix for it
- An SP isn't in `Normal` mode
- A pool is above its Alert threshold or is rebalancing
- A replication session is not healthy, or its last sync is older than its RPO
- There are active `critical` or `error` alerts you can't explain

After the change, run the routine again and compare the two results.

## Health Check Summary

![Health Check Summary](../../../../../assets/storage-dell-unity-hc-health-check-summary.svg)

| Check | Command (after `uemcli <switches>`) | Healthy |
|---|---|---|
| System health | `/sys/general show -detail` | OK (5) |
| No unexplained alerts | `/event/alert/hist show -severity error` | None you don't already know about |
| Both SPs normal | `/env/sp show` | spa and spb: `Mode = Normal`, OK (5) |
| All drives OK | `/env/disk show` | All OK (5) |
| Pools have space | `/stor/config/pool show -detail` | Below the pool's Alert threshold; OK (5) |
| LUNs and file systems OK | `/stor/prov/luns/lun show`, `/stor/prov/fs show` | All OK (5) |
| Replication OK | `/prot/rep/session show` | OK (5); last sync within RPO |

## Daily Health Check Sequence

![Daily Health Check Sequence](../../../../../assets/storage-dell-unity-hc-daily-health-check-sequence.svg)

```d2
direction: down

start: "In Unisphere, check system health, storage processors,\npools, disks and replication" {shape: rectangle}
sure: "Did every check load, with no errors?" {shape: diamond}
space: "Is there enough free space in every pool?" {shape: diamond}
record: "Record the results" {shape: rectangle}
keep: "Record the problem\nDon't delete data or snapshots\nDon't change replication" {shape: rectangle}
help: "Find the cause with the storage team\nContact Dell support if you aren't sure\nIf space is low, say it's urgent" {shape: rectangle}
again: "After an approved fix, check again" {shape: rectangle}

start -> sure
sure -> keep: "No or not sure"
sure -> space: "Yes"
space -> keep: "No or not sure"
space -> record: "Yes"
keep -> help -> again -> start
```

*This is a general safety rule, not a Dell procedure.*

## Verify

- Every command returned output from the right array (its own name and serial number in `/sys/general show`)
- Every Health state was read, not only the first screen
- Results, and any problem found, are in the log or change record

---

## See also

- [Unity — Procedures](../procedures/)
- [Unity — CLI Reference](../cli-reference/)
- [Unity — Common Issues](../../troubleshooting/common-issues/)
