---
tags:
  - servicenow
  - templates
  - incident-management
description: "Root cause analysis template: summary, timeline, cause and contributing factors, five whys, actions with owner and date, and a filled-in example."
---
# Root Cause Analysis Template

<div class="kb-summary">
After a larger incident: what happened, why, and what do we change? With a template and a filled-in example.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

t: "Timeline"
w: "Why?\nSeveral times"
f: "Contributing\nfactors"
a: "Actions with\nname and date"
c: "Checked after\n3 months"

t -> w -> f -> a -> c
```

## When?

After each incident with the highest priority, after data loss, and when the same thing happens for the third time. Within **five working days**, as long as people still remember.

## Ground rules

- It's about how it could happen, not about who did it. *Human error* is never the cause. Ask why the error was so easy to make.
- Write down only what can be proven. Mark assumptions.
- There's hardly ever just one cause.

## Template

```text
ROOT CAUSE ANALYSIS         INC________ / PRB________       Date:          Written by:

1. IN THREE SENTENCES
   (for people who read nothing else)

2. IMPACT
   From / until (time zone):
   Who, how many, what didn't work:
   Data lost?

3. TIMELINE
   Time     What happened                                     Source
            began
            noticed, by whom or what
            first action
            cause found
            works again
            everything normal

4. CAUSE
   Trigger:
   Why did that lead to a failure?

5. CONTRIBUTING FACTORS
   Why didn't we notice it earlier?
   Why did it take so long?

6. WHAT WENT WELL

7. ACTIONS
   What                                   Kind        Who          Until       Ticket
```

## Example

```text
1. IN THREE SENTENCES
   On January 14, nobody could sign in to the shop from 08:02 to 09:17 CET. The certificate
   of the sign-in service had expired. Nobody was warned, because the server had been
   missing from monitoring since its move in October.

3. TIMELINE
   08:02    certificate expires                               certificate
   08:09    first call at the service desk                    INC0045120
   08:31    on-call suspects the network, restarts firewall   chat
   08:54    cause found in the log of the application         log
   09:17    new certificate installed, sign-in works          monitoring

4. CAUSE
   Trigger: certificate expired.
   Why?  Not renewed.         Why?  Nobody knew.
   Why?  No warning.          Why?  Server not in monitoring.
   Why?  The checklist for moving servers doesn't contain monitoring.

7. ACTIONS
   Compare monitoring with the CMDB daily  prevent     Kim     01-31      CHG0031300
   Renew certificates automatically        prevent     Lee     02-28      PRB0004001
   Test sign-in from outside each minute   notice      Kim     01-24      CHG0031301
   Add monitoring to the moving checklist  prevent     Pat     01-20      KB0010233
```

## Good actions

| Weak | Better |
|---|---|
| Be more careful | The system prevents it, or asks |
| Train employees | Checklist, automation, better error message |
| Extend monitoring | *Alert 30 days before a certificate ends, to group X* |

Three that get done are better than ten on a list. Look after three months: are they done, and has it happened again?

## In ServiceNow

Create a **problem** from the incident, and connect the incidents that belong to it. Cause and workaround go there. If a workaround exists, publish it as a *known error*, so that the service desk finds it. Actions become changes or problem tasks.

## Sources

- [Google: Postmortem culture](https://sre.google/sre-book/postmortem-culture/)
- [Incident states](https://www.servicenow.com/docs/r/it-service-management/incident-management/c_IncidentManagementStateModel.html)

## See also

- [Incident Resolution](../../incident-management/resolution/index.md)
- [Change Closeout](../../change-management/closeout/index.md)
