---
tags:
  - operations
  - vmware
  - vxrail
description: "Why the VxRail scripts were removed, and what to check before an upgrade."
---
# VxRail Appliance — Scripts

<div class="kb-summary">
Why the VxRail scripts were removed, and what to check before an upgrade.

*Applies to: VxRail 7.x / 8.x*
</div>
![VxRail Appliance — Scripts](../../../../../assets/virtualization-vmware-vxrail-operations-scripts.svg)

---

## Before you begin

- **People:** involve the VxRail, storage and network teams, and the app owners
- **Access:** sign in to VxRail Manager and vCenter with your own account. View-only access is enough for most of these checks
- **Guide:** have Dell's guide and release notes for your exact version
- **Stop if:** anything is blank, missing, faulty or unclear. Don't start or continue a change

---

## Why the scripts were removed

!!! danger "All five scripts on this page were removed. Don't use saved or scheduled copies"
    We tested the two upgrade checks on the VxRail script pages. We used **fake** commands that couldn't connect to any system. The other scripts weren't tested, so they were removed too. **Turn off automation that uses them to approve an upgrade, and don't trust past results.** If one is your only alert, set up and test a replacement before you turn it off. Until then, check by hand.

| Test result | What happened |
|---|---|
| No hosts, or an empty host list | **Both checks passed when VxRail Manager returned an empty list.** One also passed when vCenter found no hosts |
| The check for a running upgrade failed | One said it was **safe to upgrade**. The other didn't check for a running upgrade |
| vSAN health | One never checked it, but could still say **"Ready to upgrade"** |
| Host health values | One only accepted `NORMAL`, and the other only accepted `Healthy`. Examples in Dell EMC's *VxRail RESTful API Cookbook* (August 2020, for versions 4.5.3x, 4.7.x and 7.0.x) include `Healthy`, `Error` and `Critical`, but not `NORMAL` |

Both checks caught an unhealthy host in our tests, and one caught a running upgrade. These tests used sample data, not a real system. Some of the removed scripts also put passwords in commands or settings, or skipped security checks. If you used a real password in an old command or script, tell your security team. If an upgrade or other change is running, ask Dell support before you change it.

## Before an upgrade

```d2
direction: down

plan: "Read Dell's guide and release notes\nfor the exact versions" {shape: rectangle}
busy: "Are any upgrades or other changes\nstill running?" {shape: diamond}
leave: "Don't start, stop or restart anything\nGet help if you aren't sure" {shape: rectangle}
health: "Are all expected hosts, vSAN and\nalarms checked and healthy?" {shape: diamond}
backup: "Are there tested backups on a separate system,\nand has the plan been approved?" {shape: diamond}
stop: "Don't start\nGet help from the VxRail team and Dell support" {shape: rectangle}
go: "Start from VxRail Manager, using Dell's guide\nWatch it until it finishes" {shape: rectangle}
after: "Check everything again\nHave the owners check their systems" {shape: rectangle}

plan -> busy
busy -> leave: "Yes or not sure"
leave -> busy: "Check again"
busy -> health: "No"
health -> stop: "No or not sure"
health -> backup: "Yes"
backup -> stop: "No or not sure"
backup -> go: "Yes"
go -> after
```

*This is a general safety rule, not a Dell procedure.*

1. In VxRail Manager and vCenter, check whether **any** upgrade or other change is running. If you can't tell, stop.
2. Check that **every expected host** is listed, connected and healthy. An empty or incomplete list **isn't a pass**.
3. Check **all** vSAN health results, data that's still syncing, free space and disks in vCenter.
4. Check alarms, hardware, time, DNS, networks, backups and cluster settings against Dell's guide.
5. Make sure there are tested backups on a **separate** system. Get approval, and have a plan in case something goes wrong.
6. If anything is blank, missing, faulty or unclear, **don't start**. Contact the VxRail team and Dell support.

**If an upgrade is already running,** don't cancel it, start another or restart anything, including VxRail Manager. Contact the VxRail team and Dell support if you aren't sure.

## If you write your own checks

- Treat **UNKNOWN** as a problem and return an error code. Use it for failed commands, timeouts, and blank, missing or unexpected results.
- Check that you got **every expected host**. Only accept health values listed in Dell's guide for your version.
- Include vSAN, alarms and running upgrades. **A failed check never means that nothing is running.**
- Never put passwords in scripts or commands, or turn off certificate or SSH key checks.
- Don't send `POST`, `PUT`, `PATCH` or `DELETE` requests from a check.
- Test healthy, failed, blank, incomplete and faulty results. Then test it safely on a real system with your version.
- A script can't approve an upgrade. Someone must check the results.

---

## See also

- [VxRail — CLI Reference](../cli-reference/)
- [VxRail — Procedures](../procedures/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
