---
tags:
  - dr
description: "Checks after a change: order of checks, comparison with the values from before, when to go back, how long to watch, and closing the ticket."
---
# Post-Change Health Check

<div class="kb-summary">
Prove that the change works and that nothing around it broke, while going back is still easy.
</div>

---

## Check in this order

1. **The changed system:** is it running, with the right version?
2. **The changed function:** try it as a user would.
3. **Logs:** are there errors that weren't there before?
4. **What it needs, and what needs it:** do neighbors work, including nightly jobs and interfaces?
5. **Values:** compare with the ones from before.
6. **Protection:** are monitoring, backup, replication and the redundant part working again? Did you end the maintenance mode?

Point 6 is the one people forget most.

---

## Continue or go back?

```d2
direction: down

c: "Checks done"
o: "Is everything as before,\nor better?" {shape: diamond}
w: "Watch it for the agreed time"
k: "Do you know the cause, and can you fix it\nbefore the latest time for going back?" {shape: diamond}
f: "Fix it, then check again"
b: "Go back as planned"

c -> o
o -> w: "Yes"
o -> k: "No"
k -> f: "Yes"
k -> b: "No, or not sure"
f -> c
```

Decide the latest time for going back **before** the change. Under stress, everyone wants to try "just one more thing".

---

## How long to watch

Examples:

| Change | Check again | Why |
|---|---|---|
| Small and well known | After 30 minutes | |
| Medium | After 1 hour, and the next morning | The night jobs and the backup have run |
| Large | Every day for a week | The first full working day, and the weekly jobs |

Things that only show later: memory that fills slowly, month-end work, certificates, and the first failover.

---

## Close the ticket

- [ ] All checks are done, with [evidence](../evidence/index.md)
- [ ] The first backup after the change succeeded
- [ ] Temporary things are gone: snapshots, firewall rules, accounts, silenced alerts
- [ ] The DR site got the same change, or has a date for it
- [ ] Documentation and [runbooks](../../runbooks/index.md) are updated
- [ ] Open points have an [owner and a date](../follow-up/index.md)

## See also

- [Pre-Change Checks](../pre-change/index.md)
- [Daily Checks](../daily-checks/index.md)
