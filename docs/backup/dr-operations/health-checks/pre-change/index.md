---
tags:
  - dr
description: "Checks before a change: timeline, checklist, go or no-go decision, the values to save, and how to be sure of the backup."
---
# Pre-Change Health Check

<div class="kb-summary">
Only change a system that's healthy, and only when you know how to go back. Otherwise you can't tell whether the change caused a problem.
</div>

---

## Timeline

```d2
direction: right

d: "1 day before\nhealth, backup, notice"
h: "30 minutes before\ngo or no-go"
n: "Just before\nsave the values"
c: "Change"
p: "Post-change\nchecks"

d -> h -> n -> c -> p
```

---

## One day before

- [ ] The change is approved, and everyone affected knows the time
- [ ] The affected systems are healthy, with no open incident
- [ ] The way back is written down, with the **time** it takes and the latest moment to start it
- [ ] It was tried on a test system
- [ ] A fresh backup exists, and you know how to restore it
- [ ] You can sign in, also **without** the system you're changing: console, local account
- [ ] The people you need are available, and the support contract is valid

---

## Is the backup good enough?

- Look at the restore point itself: date, size, no warnings. The schedule alone proves nothing.
- For risky changes, restore something from it first.
- **A VM snapshot isn't a backup.** It's on the same storage, and it grows. It's useful for a quick way back. Remove it within the time that your platform recommends.
- Some systems must not be set back with a snapshot, such as members of a cluster. Check the vendor's guide.
- Databases and applications often change their data format. Then going back needs a restore, and **new data since the change is lost**.

---

## Go or no-go

| Situation | Decision |
|---|---|
| Everything is checked | Go |
| A small alert that has nothing to do with it | Go, and write it down |
| No good backup | **No-go** |
| Open incident on the system or on something it needs | **No-go** |
| An important person or approval is missing | **No-go** |
| Something behaves strangely | **No-go** until you know why |

Anyone may say no. Moving a change costs less than an outage.

---

## Save these values

| Value | Before | Time |
|---|---|---|
| Error rate | | |
| Response time, 95th percentile | | |
| CPU and memory | | |
| Free disk space | | |
| Active connections or sessions | | |
| Version and configuration | | |

Take them at a time with similar load, or note the difference.

## See also

- [Post-Change Checks](../post-change/index.md)
- [Evidence](../evidence/index.md)
- [Backup Validation](../../backup-validation/index.md)
