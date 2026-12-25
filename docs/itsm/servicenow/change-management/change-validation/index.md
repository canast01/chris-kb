---
tags:
  - servicenow
  - change-management
description: "Change validation: record values before the change, compare after it, checks by kind of change, how long to watch, and who confirms the result."
---
# Change Validation

<div class="kb-summary">
Did it work, and is everything else still working? Measure before the change, so that you can compare afterward.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

b: "Before:\nmeasure"
c: "Change"
a: "After:\nsame measurement"
u: "User tests"
w: "Watch"

b -> c -> a -> u -> w
a -> b: "compare"
```

## Before and after

If you only look afterward, you don't know whether an error is new. On Linux, for example:

```bash
state() {
  systemctl --failed --no-legend --plain | awk '{print "failed", $1}'
  ss -Htln | awk '{print "listens", $4}' | sort -u
  findmnt -rn -o TARGET,SOURCE | sort
  ip route | sort
}
state > before.txt
# ... the change ...
state > after.txt
diff before.txt after.txt && echo "no difference"
```

Each difference needs an explanation. Add the errors since the start:

```bash
journalctl -p err --since "1 hour ago" --no-pager | tail -30
```

## By kind of change

| Change | Check |
|---|---|
| Updates | New version is there, services run, nothing waits for a restart |
| Application | Sign in, one real transaction, error rate, response time |
| Network | Neighbors and routes as before, test destinations in **both** directions |
| Database | Application can write, replication runs, backup job works |
| Certificate | New end date, complete chain, from outside **and** from a phone |
| Firewall | What's allowed works, **what's forbidden is still blocked** |
| Storage | All paths back on every server, response time, no rebuild running |

And always: monitoring is on again, and tonight's **backup** runs.

## Who tests?

- Not only the person who did it. They test what they thought of.
- Somebody from the department does something real. *The page loads* isn't a test.
- Agree with them **before** who's available at 11 p.m.

## Watch

| Risk | How long | Including |
|---|---|---|
| Low | 1 hour | |
| Medium | Until the next working day, 11 a.m. | Morning load |
| High | 2 to 3 working days | Night jobs, backup, first Monday |

Some errors only appear at the end of the month. Tell the on-call colleague what was changed. The first question for each new alert is: *what was changed?*

## Write it down

In the change: what was tested, by whom, at what time, with what result. In ServiceNow, that belongs in the task *Post implementation testing*. If something isn't right: a new incident, connected with the change.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)

## See also

- [Change Closeout](../closeout/index.md)
- [Post-Upgrade Validation](../../lifecycle/post-upgrade-validation/index.md)
