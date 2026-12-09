---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Dell PowerScale escalation: checks first, isi status, events and support bundles to collect, and opening and updating a Dell Support case, from Dell's OneFS 9.13 guides."
---
# PowerScale — Escalation

<div class="kb-summary">
How to escalate a PowerScale problem to Dell Support: what to check first, the information and logs to collect with isi commands from Dell's OneFS guides, and how to keep the case moving.

*Applies to: PowerScale (Isilon) OneFS 9.x*
</div>

![PowerScale — Escalation](../../../../../assets/storage-dell-powerscale-troubleshooting-escalation.svg)

## Before you begin

<!-- b1-ps -->
Commands come from Dell's **PowerScale OneFS 9.13 CLI Command Reference**, and only read information. Nothing was run
on a real cluster. Have your cluster serial number and support contract details ready.

## Check First

1. Run the [health-check routine](../operations/health-checks.md) and note what failed.
2. Check [Common Issues](common-issues.md) and [Known Issues](known-issues.md).
3. Note when the problem started, what changed, and who is affected.

## Information to Collect

```text
isi version
isi status --verbose
isi event groups list
isi job status
isi sync reports list
```

## Support Bundle

```text
isi diagnostics gather start
isi diagnostics gather status
```

`isi_gather_info` also collects a bundle. Use the one Dell Support asks for, and their upload instructions.

## Open the Case

Open the case on [Dell Support](https://www.dell.com/support/home) or by phone, with the cluster serial number, OneFS
version, symptoms, timeline, business impact and the output above. Ask for a higher severity if production access is
down.

## While the Case Is Open

- Don't make changes Dell hasn't agreed to, especially reboots, smartfails or SyncIQ recovery steps.
- Record every action and its time in the case.

## Verify resolution

- Dell has confirmed the cause and the fix
- The health-check routine passes again

---

## See also

- [PowerScale — Diagnostics](../diagnostics/)
- [PowerScale — Common Issues](../common-issues/)

---
