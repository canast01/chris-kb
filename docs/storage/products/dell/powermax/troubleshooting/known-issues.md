---
tags:
  - troubleshooting
  - powermax
  - dell
  - known-issues
description: "Where to find real Dell PowerMax known issues, and problems that look like bugs but usually are not, with read-only checks for each."
---
# Dell PowerMax — Known Issues and Error Codes

<div class="kb-summary">
Where to find Dell's known issues for your version, and problems that look like bugs but usually aren't.

*Applies to: PowerMax 2500 / 8500 (PowerMaxOS 10.x), Unisphere 10.x, Solutions Enabler 10.x*
</div>

!!! danger "There are no SRDF fixes on this page"
    The wrong SRDF command can **overwrite the newest data**. Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for your version.

```d2
direction: down
err: "You see an error"
srdf: "Is SRDF involved?" {shape: diamond}
saf: "Stop. Use the SRDF safety steps"
rn: "In Dell's release notes?" {shape: diamond}
fix: "Follow Dell's fix or workaround"
tab: "Check the tables below"
case: "Open a Dell case"
err -> srdf
srdf -> saf: "Yes"
srdf -> rn: "No"
rn -> fix: "Yes"
rn -> tab: "No"
tab -> case: "not solved"
```

## Before you begin

- **This isn't a list of Dell's bugs.** For those, read the **release notes** for your versions of PowerMaxOS, Unisphere and Solutions Enabler
- **Write down** all three versions, the array's ID, the exact message and the time
- **These commands only read:**

```text
symcli                              # Solutions Enabler version
symcfg list                         # arrays this server can see
symcfg list -dir all -sid <SymmID>  # directors
symevent list -sid <SymmID> -start <hh:mm> -end <hh:mm> -v
```

## Host Access

| What you see | Usual cause | What to do |
|---|---|---|
| The host can't see its devices | Zoning, or the host isn't in the masking view | Check with `symaccess list logins -sid <SymmID>` and `symaccess -sid <SymmID> show view <MvName> -detail` |
| iSCSI paths are lost after an address change | The host still uses the old address | Plan the change on the host too. **Check the other paths work first** |

## SRDF

| What you see | What to do |
|---|---|
| An SRDF/S pair shows `Not Ready` | **Don't resume it just because the link works again.** Protect R2, then follow the [safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) |
| SRDF/A is falling behind | See [SRDF/A — Common Issues](../../srdf-a/troubleshooting/common-issues.md#srdfa-is-falling-behind) |

## Unisphere

| What you see | Usual cause | What to do |
|---|---|---|
| `Array unavailable` | Several causes are possible | **Don't restart services to see if it helps.** Other tools, including SRDF protection, may use them. Check the array another way, save the logs, and contact Dell |
| No performance data | The array may not be registered for performance data | Check its registration in Unisphere's performance settings, with Dell's guide |

## Solutions Enabler

| What you see | Usual cause | What to do |
|---|---|---|
| No arrays or devices are found | The server can't reach the array. It needs small **gatekeeper** devices from the array | Check zoning, masking and gatekeepers. `symcfg discover` then rebuilds this server's own database. It doesn't change the array |
| It fails only from a **remote** client | The client can't reach the Solutions Enabler server, or its service name is missing | Check port 2707, and the `netcnfg` file on the client |
| A background program (daemon) has stopped | Several causes are possible | **Don't restart them all.** One of them, `storrdfd`, can protect SRDF groups. Contact Dell |

## Verify

- The error is gone, and `symevent list` shows nothing new
- The host sees **all** its paths
- SRDF pairs are in the state you expect
- The cause is in your records, with Dell's article number if there is one

## See also

- [Common Issues](common-issues.md)
- [Diagnostics](diagnostics.md)
- [Escalation](escalation.md)
- [SRDF/A — Known Issues](../../srdf-a/troubleshooting/known-issues.md)
- [SRDF/S — Known Issues](../../srdf-s/troubleshooting/known-issues.md)
