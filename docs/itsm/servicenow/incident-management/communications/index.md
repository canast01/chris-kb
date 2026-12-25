---
tags:
  - servicenow
  - incident-management
description: "Incident communication: rhythm by priority, message templates to copy, one person who informs, channels that still work, and communication plans in ServiceNow."
---
# Incident Communications

<div class="kb-summary">
People can live with a failure. What makes them angry is hearing nothing. Rhythm, texts and channels for incidents.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

t: "Team that\nsearches"
c: "One person\ninforms"
u: "Users"
m: "Management"
d: "Service desk"

t -> c: "every 30 minutes"
c -> u: "what you notice"
c -> m: "impact, decision"
c -> d: "answer for\ncallers"
```

## Rhythm

| Priority | First message | Then | At the end |
|---|---|---|---|
| Critical | Within 15 minutes | Every 30 minutes | At once |
| High | Within 30 minutes | Every hour | At once |
| Others | In the ticket | When something changes | In the ticket |

**Keep to the time you named, even without news.** *We're still searching, next message at 11:00* is a good message.

## Texts

**First message**

```text
Subject: [Disruption] Sign-in to the online shop doesn't work

Since 9:40 CET you can't sign in to the shop. Orders already placed aren't lost.
We're looking for the cause.
What you can do: take orders by phone and write them down.
Next message: 10:30 CET.                                   INC0045120
```

**In between**

```text
Subject: [Disruption, update 10:30] Sign-in to the online shop

We've found the cause and are repairing it. We expect sign-in to work again by 11:15 CET.
Next message: 11:15 CET at the latest.                     INC0045120
```

**Finished**

```text
Subject: [Solved] Sign-in to the online shop works again

Since 10:57 CET you can sign in again. If it doesn't work, close the browser once.
If that doesn't help, call the service desk.
We're examining how this could happen.                     INC0045120
```

**For management**

```text
Shop sign-in down since 9:40, about 200 employees and all customers, estimated 9,000 per hour.
Cause: expired certificate. Repair is running, expected end 11:15.
Decision needed: none.                                     Next message 11:15
```

## Rules

- **One person informs**, and it isn't the one who repairs.
- Write what people notice and what they can do. No server names, no guesses about the cause.
- Only name a time if you believe in it. Rather a time for the next message.
- Never blame a person or a vendor.
- After an attack, security and legal decide what's written. **Don't use the mail system if it could be affected.**

## If mail and chat are down

Prepare this before it happens:

- Phone list on paper or on the phone, not only on the network drive
- Status page that runs somewhere else
- Text message or a second chat outside your own network
- Announcement on the service desk's phone. It saves hundreds of calls

## In ServiceNow

- **Additional comments** go to the caller. **Work notes** stay inside. Mixing them up is the most frequent mistake.
- For a major incident, a **communication plan** creates the messages as tasks with a rhythm. In the workbench, tab **Communicate**: write (**Compose**), send, and skip once (**Snooze**).
- Connected child incidents inform all their callers when it's solved.

## Sources

- [Tab Communicate](https://www.servicenow.com/docs/r/it-service-management/incident-management/mi-workbench-communicate-tab.html)
- [Process for major incidents](https://www.servicenow.com/docs/r/it-service-management/incident-management/major-incident-management-process.html)

## See also

- [Incident Escalation](../escalation/index.md)
- [Change Communication](../../change-management/change-communication/index.md)
