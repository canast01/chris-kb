---
tags:
  - servicenow
  - change-management
description: "Change closeout: choose an honest close code, clean up, update the CMDB, decide whether a review is needed, and learn from failed changes."
---
# Change Closeout

<div class="kb-summary">
A change is only finished when it is written down, cleaned up, and the CMDB is right again.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

v: "Tested"
c: "Clean up"
m: "CMDB correct"
r: "Review needed?"
x: "Closed"

v -> c -> m -> r -> x
```

## Close code

| Code | When |
|---|---|
| **Successful** | As planned, in time, nothing unexpected |
| **Successful with issues** | Goal reached, but something was different from the plan |
| **Unsuccessful** | Goal not reached, or went back |

Nobody is blamed for *with issues*. If 100 % are *Successful*, people are not telling you something.

**Close notes** for the next person:

```text
Done:       core switch 2 updated from 9.3(10) to 9.3(13), 22:05 to 22:41 CET
Different:  restart took 19 instead of 12 minutes. Plan with 25 next time
Tested:     ports, neighbors, 5 test servers, telephone. All good
Open:       old firmware file is deleted on January 20, task CTASK0012345
```

## Before you close

- [ ] Tests are finished and confirmed
- [ ] Monitoring and alerts are on again
- [ ] Snapshots, temporary rules, rights and accounts are gone, or have a task with a date
- [ ] Documentation and diagrams are up to date
- [ ] Incidents from the change are connected
- [ ] Everybody is informed
- [ ] All change tasks are closed

## CMDB

- [ ] New devices are there, removed ones are *Retired*
- [ ] Version, address, place and owner are right
- [ ] Relationships are right

If Discovery does it by itself, look after the next run whether it worked.

## Review

Needed after each emergency change, each time you had to go back, each incident caused by a change, and for large projects. 30 minutes within a week:

1. What was planned, and what happened?
2. What helped?
3. What surprised us, and how could we have known before?
4. What do we change? **One to three points, each with name and date.**

It's about the process, not about who's to blame. Otherwise nobody will tell you anything next time.

## Look at it as a whole

Every three months:

| Question | If it rises |
|---|---|
| Share of changes that failed | Better tests, smaller steps |
| Share of emergency changes | Normal way is too slow, or there's a lack of planning |
| Incidents within 2 days after a change | [Tests afterward](../change-validation/index.md) don't find enough |
| Changes that took longer than planned | Estimate from old changes, not from feeling |

ServiceNow has the *Change Success Score* for each team. It needs an *ITSM Professional* subscription. Use it to help, not as a ranking.

## Sources

- [Process a change request](https://www.servicenow.com/docs/r/it-service-management/change-management/t_ProcessAChangeRequest.html)
- [Change Success Score](https://www.servicenow.com/docs/r/it-service-management/change-management/change-success-score.html)

## See also

- [Change Validation](../change-validation/index.md)
- [Root Cause Analysis Template](../../templates/rca-template/index.md)
