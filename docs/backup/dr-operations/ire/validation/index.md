---
tags:
  - dr
description: "Validate restored systems before they return to production: four approvals, technical and business checks, what to measure, and common problems."
---
# IRE — Validation

<div class="kb-summary">
Four approvals stand between a restored system and production: security, technical, business, and the recovery lead. Each one can say no.
</div>

---

## Four approvals

```d2
direction: right

s: "Security\nno sign of the attacker"
t: "Technical\nthe system works"
b: "Business\nthe data is right"
l: "Recovery lead\napproves in writing"
p: "Return to\nproduction"
x: "Back to the\nclean room"

s -> t -> b -> l -> p
s -> x: "No"
t -> x: "No"
b -> x: "No"
l -> x: "No"
```

| Approval | Who | Checks |
|---|---|---|
| **Security** | Incident response team | Scans, accounts, scheduled tasks, the attacker's known tricks. The way in is closed |
| **Technical** | System owner | Services run, updates are installed, logs are normal, passwords and keys are new, backup and monitoring are ready |
| **Business** | Application owner | Recent records exist, totals and counts are plausible, the main tasks work |
| **Lead** | Recovery lead | All three are signed. The order fits. Known gaps are accepted in writing |

---

## Business check

Give application owners a short list, prepared **before** any incident:

- [ ] The newest record: what date and time does it have?
- [ ] Known totals: number of customers, open orders, last invoice number
- [ ] Three typical tasks from start to finish
- [ ] Interfaces to other systems, without sending anything real
- [ ] What's missing, and who enters it again?

---

## Measure

| Measure | From | To |
|---|---|---|
| Recovery time | Service lost | Users work again |
| Data loss | Date of the restored data | Service lost |
| Restore, scan, approval | Start of each step | End of each step |

Write the times down **as they happen**, in one shared log:

```bash
# A small helper for a shared time line, in UTC
note() { printf '%s %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" | tee -a ~/recovery-timeline.log; }

note "Restore of <system> started"
note "Restore of <system> finished, scan started"
```

---

## Common problems

| Problem | Solution |
|---|---|
| The test works, but with production data or a production address | Check all connection settings before starting. In a well-isolated environment, this fails instead of doing damage |
| Fewer rows than expected | The recovery point is older. Decide with the owner: accept it, enter it again, or try a later copy with a new scan |
| Times look wrong | Check the time zone and time server in the recovery environment |
| Owners can't get in | Create and test their accounts before an incident |
| Approval takes longer than the restore | Agree on the list and on deputies beforehand, and practise it in a [test](../../recovery-testing/index.md) |

---

## Sources

- [NIST SP 800-184: cybersecurity event recovery](https://csrc.nist.gov/pubs/sp/800/184/final)

## See also

- [IRE — Restore](../restore/index.md)
- [Recovery Testing](../../recovery-testing/index.md)
