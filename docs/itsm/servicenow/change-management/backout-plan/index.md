---
tags:
  - servicenow
  - change-management
description: "Backout plan: calculate the latest time for the decision, ways back by kind of change, an example to copy, and what to do after going back."
---
# Backout Plan

<div class="kb-summary">
How do we get back, how long does it take, and when at the latest do we decide? Written before the change, not during it.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

s: "Start"
t: "Working?"
d: "Time for the\ndecision reached?"
b: "Go back"
v: "Test everything again"
o: "Done"

s -> t
t -> o: "yes"
t -> d: "no"
d -> t: "not yet:\nkeep trying"
d -> b: "yes:\nno discussion"
b -> v
```

## Calculate the latest time

```text
End of the window                      02:00
- test after going back    20 min
- way back, measured       35 min
- reserve                  15 min
= latest time to decide                00:50
```

At 00:50, if it isn't working, you go back. **Even if it's almost done.** Decide beforehand who says so. Ideally that's not the person who's typing.

## When to go back

- The service doesn't run by the time above.
- More errors than before, and you don't know why.
- Something happens that nobody expected.
- A step can't be done as planned, and the plan has no answer.
- Another service has problems.

## Ways back

| Change | Way back | Watch out |
|---|---|---|
| VM: update, setting | Snapshot | Delete it after 1 to 3 days. Not for domain controllers without thought, and not for databases that others write to |
| Configuration | Saved file | Save it directly before the change |
| Software package | Earlier version | Is it still in the repository? |
| Database structure | Script for going back, or restore | **New data since then is lost** with a restore |
| Network device | Saved configuration, automatic way back | Second way in |
| Firmware | Often impossible | Ask the vendor before |
| Certificate | Old certificate | Only works until it expires |
| DNS | Old entry | Lower the TTL a day before |
| Cloud, Terraform | Earlier version from Git, then `plan` | Deleted resources don't come back with their data |

If there's **no** way back, say so in the change. Then the preparation has to be better, and the approval higher.

## Example

```text
Way back for:     update of the web server from 1.26 to 1.28
Prepared:         configuration saved to /root/before-CHG0031234.tgz, package 1.26 is there
Decision:         at 00:50 at the latest, by <name>
Steps:            1. Take web01 out of the load balancer                2 min
                  2. Stop the service, install 1.26                     5 min
                  3. Put the saved configuration back, start            3 min
                  4. Test: start page, sign-in, order                  10 min
                  5. Back into the load balancer, same for web02       15 min
Tested:           on web-test on January 12, took 33 minutes
```

## After going back

1. Test the same things as after a successful change.
2. **Save logs before anything is cleaned up.** Otherwise it fails for the same reason next time.
3. Inform everybody: [texts](../change-communication/index.md).
4. Close the change as *Unsuccessful*, with cause.
5. If the service is still disturbed: open an incident. Don't continue in the change.
6. The next attempt is a **new** change that says what's different.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)

## See also

- [Rollback Procedure](../../lifecycle/rollback-procedure/index.md)
- [Change Validation](../change-validation/index.md)
