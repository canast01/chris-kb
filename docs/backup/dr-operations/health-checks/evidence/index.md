---
tags:
  - dr
description: "Save evidence for changes, incidents and audits: what to collect, commands, file names, keeping secrets out, and proof that a file wasn't changed."
---
# Evidence and Audit Trail

<div class="kb-summary">
Good evidence answers three questions later: what was the state, who did what, and when? Save it while you work. Afterwards, it's often gone.

*Applies to: any change or incident. The commands are for Linux*
</div>

---

## What to save

| For | Save |
|---|---|
| **A change** | State before and after, commands and output, who approved it |
| **An incident** | First alert, timeline, decisions, logs from the time in question |
| **A recovery test** | Start and end times, age of the data, result, owner's confirmation |
| **An audit** | Reports straight from the system, with date and scope |

Text is better than a screenshot, because you can search and compare it.

---

## How it moves

```d2
direction: right

c: "Collect\nwith date and time"
r: "Remove secrets\nand personal data"
h: "Checksum\nfor incidents and audits"
s: "Store in the ticket\nor a protected folder"
d: "Delete when the\nretention ends"

c -> r -> h -> s -> d
```

---

## Commands

```bash
# Record a whole terminal session. End it with: exit
script -a "$(date -u +%Y%m%dT%H%MZ)_$(hostname -s)_change.log"

# Save one output, with its time
{ date -u; df -h; } | tee "$(date -u +%Y%m%dT%H%MZ)_$(hostname -s)_disk.txt"

# Logs from a certain time, before they're overwritten
journalctl --since "2026-01-15 02:00" --until "2026-01-15 04:00" > journal.txt

# Checksums, and later the check that nothing changed
sha256sum *.txt *.log > SHA256SUMS
sha256sum -c SHA256SUMS
```

Keep `SHA256SUMS` in another place than the files. Whoever can change both can hide a change.

**File names:** date and time first, then the system, then the topic. For example, `20260115T0200Z_web01_disk.txt`.

---

## Rules

- **Remove passwords, keys and tokens** from output before you attach it. Look at configuration files most carefully.
- **Security incident?** Stop and ask the security team first. Restarting or cleaning a system can destroy evidence, and they may need an exact copy.
- Use UTC, or write the time zone next to each time.
- Don't keep the only copy on your laptop.
- How long to keep it: ask your auditor and the legal team. Personal data also has a **maximum**.

---

## Checklist

- [ ] State before the change is saved **before** you start
- [ ] The same commands are used before and after
- [ ] Every file has a time and a system name
- [ ] Secrets are removed
- [ ] Someone else can find it without you

## See also

- [Pre-Change Checks](../pre-change/index.md)
- [Post-Change Checks](../post-change/index.md)
- [Recovery Testing](../../recovery-testing/index.md)
