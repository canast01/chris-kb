---
tags:
  - operations
  - vmware
  - vsphere-8
description: "Review vSphere alarms each week: give each one an owner, fix the cause, and tune the ones that nobody needs."
---
# Alert Review

<div class="kb-summary">
Go through open alarms once a week, so that a real one gets noticed.

*Applies to: vSphere 8.0*
</div>

```d2
direction: down

a: "Open alarm"
r: "Real problem?"
o: "Owner, ticket, date"
t: "Tune the alarm,\nand write down why"
f: "Fix the cause"
a -> r
r -> o: yes
r -> t: no
o -> f
```

## Before you begin

- **Access:** read access to vCenter and to your monitoring
- **Have last week's list,** to see what came back

## 1. List the Alarms

```powershell
$root = Get-View (Get-View ServiceInstance).Content.RootFolder
$root.TriggeredAlarmState | ForEach-Object {
    [PSCustomObject]@{
        Object       = (Get-View $_.Entity).Name
        Alarm        = (Get-View $_.Alarm).Info.Name
        Status       = $_.OverallStatus
        Since        = $_.Time
        Acknowledged = $_.Acknowledged
    }
} | Sort-Object Status, Since
```

## 2. Sort Them

| Alarm | Do this |
|---|---|
| Red, no owner | Give it an owner **today** |
| Red, has an owner | Is there progress? If not, escalate |
| Yellow for more than a week | Fix it, or change the limit |
| Comes back every week | Nobody has fixed the cause. Open a problem ticket |
| Started during a change | Was it expected? Then it should be gone now |

!!! warning "Acknowledge doesn't fix anything"
    **Acknowledge** tells others that someone is working on it. **Reset to green** only hides the alarm. Check the cause first.

## 3. Look Outside vCenter

- [ ] **Hardware:** the server's own management, such as iDRAC, for disks, memory, fans and power
- [ ] **Backups:** failed jobs, and jobs that didn't start
- [ ] **Monitoring:** critical alerts, and systems that stopped sending data

A system that sends **nothing** looks healthy. Check when its last data arrived.

## 4. Tune

Change an alarm only if it never leads to work. Write down **what** you changed, **why**, **who** agreed, and **when** you'll look again. If you silence one for maintenance, set an end time.

## Verify

- [ ] Each red alarm has an owner, a next step and a date
- [ ] Every silenced alarm has a reason and an end date
- [ ] The list is saved for next week

## See also

- [Daily Health Check](daily-health-check.md)
- [Incident Response](../runbooks/incident-response.md)
- [Known Issues](../troubleshooting/known-issues.md)
