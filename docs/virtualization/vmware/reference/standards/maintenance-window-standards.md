---
tags:
  - reference
  - vmware
description: "Example maintenance window standard: planning, telling people, the point to stop, and closing the change."
---
# Maintenance Window Standards

<div class="kb-summary">
How to plan work on VMware, so that nobody is surprised and you can always go back.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: down

a: "Plan and approve"
b: "Tell people"
c: "Check health\nand backups"
d: "All good?" {shape: diamond}
e: "Do the work"
f: "Don't start"
g: "Works before the\nstop time?" {shape: diamond}
h: "Test, tell people,\nclose"
i: "Go back"

a -> b -> c -> d
d -> e: yes
d -> f: no
e -> g
g -> h: yes
g -> i: no
```

## Plan

Write in the change:

- **What** you do, on which systems, and why
- **Who** is affected, and what they will notice
- **How you go back**, and how long that takes
- **The stop time.** If it doesn't work by then, you go back
- **Who decides** during the work

**Example:** the window is 4 hours and going back takes 1 hour. Then the stop time is no later than 2 hours and 30 minutes after the start, so 30 minutes are left for tests.

**Some steps can't be undone**, such as a vSAN disk format upgrade. Say so in the change.

## Tell people

| When | Example |
|---|---|
| Normal change | 5 working days before |
| Big change | 2 weeks before, and again the day before |
| Start, delay and end | At once |

## Just before

- [ ] No open alarms and no other changes at the same time
- [ ] The backup worked. Also take a new vCenter backup
- [ ] The cluster has room for one host less
- [ ] vSAN is healthy, and nothing resyncs
- [ ] You can reach the server consoles
- [ ] Alerts for these systems are paused, **with an end time**

**One red answer? Don't start.** Moving the change is cheaper than an outage.

## After

- Do the same checks again, and compare
- Let the app owners test
- Turn the alerts on again, and delete your snapshots
- Write down what happened and what to do better

## See also

- [Maintenance window runbook](../../operations/runbooks/maintenance-window.md)
- [Host maintenance](../../operations/runbooks/esxi-host-maintenance.md)
