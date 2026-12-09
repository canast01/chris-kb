---
tags:
  - dell
  - troubleshooting
search:
  boost: 2
description: "Dell PowerMax common issues: hosts not seeing storage, capacity, SRDF, snapshots and discovery, with read-only SYMCLI checks from Dell's SE 10.x guides."
---
# PowerMax — Common Issues

<div class="kb-summary">
Common Dell PowerMax problems and safe first checks using read-only SYMCLI commands from Dell's Solutions Enabler 10.x guides: hosts that can't see storage, capacity, SRDF states, snapshots and missing arrays.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — Common Issues](../../../../../assets/storage-dell-powermax-troubleshooting-common-issues.svg)

## Before you begin

<!-- b1-pm2 -->
Commands come from Dell's **Solutions Enabler 10.5 Array Controls and Management**, **SE 10.0 SnapVX** and **SE 10.4
SRDF Family** CLI guides; all of them only read information. Fixes that change the array need an approved change and
the [safety steps](../operations/procedures.md#before-any-powermax-change).

## Common Issues

| Symptom | First checks | Notes |
|---|---|---|
| Host can't see new devices | `symaccess list logins -sid <SymmID>`, `symaccess -sid <SymmID> show view <MvName> -detail` | Check zoning, the initiator group WWNs and the port group; then rescan the host |
| Devices not in any masking view | `symaccess -sid <SymmID> list no_assignments` | Find the owner before changing anything |
| Storage resource pool filling up | `symcfg -sid <SymmID> list -srp -detail`, `symcfg list -srp -demand -type sg -sid <SymmID>` | Find which storage groups are growing |
| SRDF pair not in its normal state | `symrdf list -sid <SymmID>`, `symrdf -g <DgName> query` | **Don't resume or fail over yet.** Follow the [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change) |
| Too many snapshots on a device | `symsnapvx -sid <SymmID> list` | Find who owns each one; **don't terminate snapshots just to clear the count** |
| Array or devices missing from SYMCLI | `symcfg list`, then `symcfg discover` | `symcfg discover` rebuilds the host's SYMAPI database; it doesn't change the array |
| SYMCLI commands fail | Check the `storapid` daemon with `stordaemon` | Dell's release notes say SYMCLI operations can fail if `storapid` isn't running |
| Director or port problems | `symcfg list -dir all -sid <SymmID>`, `symevent list -sid <SymmID> -start <hh:mm> -end <hh:mm> -v` | Check the switch ports and cables too |
| Slow performance | Unisphere for PowerMax performance views | The guides we checked don't document a statistics command |

## Before You Escalate

Collect the output listed in [Escalation](escalation.md) and the times the problem started.

## Verify resolution

- The symptom has stopped and the host sees every path
- `symevent list` shows no new related events

---

## See also

- [Powermax — Diagnostics](../diagnostics/)
- [Powermax — Escalation](../escalation/)
- [Powermax — Health Checks](../../operations/health-checks/)
