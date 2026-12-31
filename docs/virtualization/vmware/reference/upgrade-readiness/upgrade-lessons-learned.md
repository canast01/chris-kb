---
tags:
  - upgrade
  - vmware
  - reference
description: "A short template for the review after a VMware upgrade: times, problems, causes, and changes for the next one."
---
# VMware — Upgrade Lessons Learned

<div class="kb-summary">
A short review after each upgrade, so that the next one is easier.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Upgrade"
b: "Review\nwithin a week"
c: "Change the checklist,\nplan or script"
d: "Next upgrade"
a -> b -> c -> d
```

Do it **within a week**, with everybody who took part. Half an hour is enough. Look for causes, and not for someone to blame.

## Template

| | |
|---|---|
| What | *part, from version, to version* |
| Date and change number | |
| Planned time / real time | |
| Result | *worked / worked with problems / went back* |

**Time for each step**

| Step | Planned | Real | Why different? |
|---|---|---|---|
| Backup | | | |
| vCenter | | | |
| One host | | | |
| Checks | | | |

**Problems**

| What happened | Cause | What helped | Could a check have found it before? |
|---|---|---|---|
| | | | |

**Changes for next time**

| Change | Who | Until |
|---|---|---|
| | | |

Vendor cases: *numbers and results*

## Questions that help

- What did we find out **during** the work that we could have known before?
- Which step took much longer than planned?
- Did anybody have to search for a password, a file or a person?
- Would the way back really have worked?
- Who noticed problems first: we, the monitoring, or the users?

## Make it useful

**A lesson counts only when something changes.** Put each one into [the last checks](pre-upgrade-checklist.md), the plan or a script, and give it a name and a date. Before the next upgrade, read the last two reviews.
