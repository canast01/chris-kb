---
tags:
  - servicenow
  - change-management
description: "Emergency change step by step: approval by phone, what to write first, change with two people, clean up temporary fixes, and complete the record afterward."
---
# Emergency Change Procedure

<div class="kb-summary">
For the moment when something is down: what you do in the first 30 minutes, who may say yes, and what follows the day after.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

Is it an emergency at all? See [Emergency Changes](../emergency-changes/index.md).

```d2
direction: down

i: "Incident is open"
a: "Get approval:\nphone is enough"
s: "Save the state"
c: "Change,\ntwo people"
o: "Working?"
b: "Go back"
d: "Next day: complete it"

i -> a -> s -> c -> o
o -> d: "yes"
o -> b: "no"
b -> a: "next idea"
```

## The first 30 minutes

1. **Incident** is open, one person leads.
2. Say in three sentences: *What's broken. What we want to change. How we get back.*
3. Get approval by phone. Write down **name and time**.
4. Create the change from the incident: right-click the header → **Create Emergency Change**. If there's no time, do it right after.
5. Inform the service desk, so that they can answer calls.

## Who may say yes?

An example to adapt. Hang up the list where on-call can see it.

| Situation | Yes from |
|---|---|
| Service is down | On-call manager and somebody technical |
| Attack is running | Head of security |
| Data is at risk | Owner of the data |
| Anything else | Team lead and a second specialist |

If **nobody** can be reached and damage is growing: do what limits the damage and can be undone, such as disconnecting a server from the network. Everything else waits. This rule must be agreed on beforehand.

## During the change

- **One change at a time.** Otherwise you never know what helped.
- Save the state first, also logs. A restart deletes traces.
- One types, one reads along: with stress and tiredness, you overlook things.
- Write down commands and times, for example in the chat of the incident.
- After an attack: security decides before you restore or restart anything. Evidence may be needed.

## What's never allowed, even now

- Switching off a security control without asking security.
- Opening a firewall for everybody "for a moment".
- Deleting the only copy of anything.
- Testing with real customer data somewhere else.

## Afterward

| When | What |
|---|---|
| On the same day | Complete the change: what, when, who approved |
| Within 24 hours | Remove temporary rules, rights and accounts. If something must stay: normal change with a date |
| Within 3 days | Same change on test and standby systems, and in templates and code |
| Within a week | [Review](../closeout/index.md): cause, and how it could have been avoided |

## Sources

- [Change types](https://www.servicenow.com/docs/r/it-service-management/change-management/change-types.html)
- [States by type](https://www.servicenow.com/docs/r/it-service-management/change-management/normal-standard-emergency-states.html)

## See also

- [Emergency Changes](../emergency-changes/index.md)
- [Incident Escalation](../../incident-management/escalation/index.md)
