---
tags:
  - servicenow
  - templates
  - change-management
description: "Change plan template to copy: goal, affected services, people, preparation, steps with time and check, decision, way back and tests, with a filled-in example."
---
# Change Plan Template

<div class="kb-summary">
A plan for larger changes to copy, already filled in with an example, so that you can see how detailed it should be.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

For everyday changes, the short texts under [Change Templates](../change-templates/index.md) are enough. Use this one if several people or several hours are involved.

```d2
direction: right

g: "Goal and\naffected services"
p: "Preparation"
s: "Steps with\ntime and check"
d: "Decision"
t: "Tests"
b: "Way back"

g -> p -> s -> d
d -> t: "go on"
d -> b: "stop"
```

## Template

```text
CHANGE PLAN                 CHG________        Version ___  of ________

1. GOAL
   What's better afterward?
   How do we see that it worked?

2. AFFECTED
   Services / servers:
   What do users notice, for how long?
   Who was informed, when?

3. PEOPLE                   Name               Phone
   Leads and decides
   Does it
   Tests technically
   Tests for the department
   Vendor, case number

4. PREPARATION              Until              Done by
   [ ] tested on ________
   [ ] backup checked
   [ ] access checked, also the second way in
   [ ] files are there, checksum compared

5. STEPS
   Time    Step                                Who    Must look like this afterward

6. DECISION
   Latest time:            Decides:
   After step ___ there's no way back.

7. WAY BACK                Duration, measured:
   Step                                        Who

8. TESTS
   What                                        Expected                   Result

9. AFTERWARD
   [ ] monitoring on    [ ] everybody informed    [ ] CMDB    [ ] snapshots deleted on ____
```

## Example for the steps

```text
   Time    Step                                Who    Must look like this afterward
   22:00   Put db02 into maintenance           Kim    Status "maintenance" in the cluster
   22:05   Update db02, restart                Kim    Version 16.9, starts without errors
   22:20   Wait until replication is level     Kim    Delay 0 seconds
   22:25   Switch over: db02 becomes main      Kim    Application writes to db02
   22:27   Test: sign in, save an order        Lee    Order can be found
   22:40   DECISION                            Pat
   22:45   Same for db01                       Kim    Version 16.9, delay 0 seconds
```

What's good about it: each step has a **check**, the decision comes **before** the last old server is touched, and three people have different tasks.

## Before it's handed in

- Have somebody read it who isn't involved. Every question from them is a gap.
- Go through it on a test system, with a clock.
- Commands belong in the plan completely. Nobody wants to search at 1 a.m.
- **No passwords in the plan.** Only where they are.

## Sources

- [Create a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_CreateAChange.html)

## See also

- [Backout Plan](../../change-management/backout-plan/index.md)
- [Deployment Procedure](../../change-management/deployment-procedure/index.md)
