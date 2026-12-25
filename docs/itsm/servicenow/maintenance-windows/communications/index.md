---
tags:
  - servicenow
  - maintenance-windows
  - change-management
description: "Communication for maintenance windows: schedule from announcement to end, who hears it how, objections, status page, and short messages to copy."
---
# Maintenance Window Communications

<div class="kb-summary">
When to announce maintenance, through which channel, and what to do if somebody objects.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

Longer texts to copy, also for delays and going back, are under [Change Communication](../../change-management/change-communication/index.md).

```d2
direction: right

a: "5 to 10 days before:\nannouncement"
r: "2 days before:\nreminder"
s: "Start"
u: "Every hour:\nstatus"
e: "End"

a -> r -> s -> u -> e
```

## Schedule

| When | What | To | How |
|---|---|---|---|
| 5 to 10 working days before | Announcement | Everybody affected | Mail, status page |
| 2 days before | Reminder | Same people | Mail or chat |
| On the day, in the afternoon | *Please sign out by 21:45* | Users | Chat, message in the application |
| Start | *Maintenance has begun* | Service desk, on-call | Chat, status page |
| Every hour, if it's longer than 2 | Status | Service desk, on-call | Chat |
| End | *Everything is available again* | Everybody who got the announcement | Mail, status page |

For regular windows that users know, the reminder is enough. **Too many mails mean that nobody reads the important one.**

## Who?

- Users of the service. From the CMDB or the groups with access, not from memory
- Owners of the dependent applications
- Service desk, always before all the others
- On-call and monitoring team
- Partners and customers with interfaces. They often have longer notice periods in the contract

## Somebody objects

That's good: better now than afterward. Answer on the same day. Does the reason count (deadline, event, trade fair)? Postpone, or do it for the others first. If not, the owner of the service decides, not IT.

## Status page

- Enter it in advance, so that it changes by itself at the right time.
- State the affected **service**, not the server.
- After the end, look at it: is it green again?
- It must run somewhere else, not on the systems you're working on.

## Short messages for the evening

```text
22:00  Maintenance on the online shop has begun. Planned until 23:30 CET.  CHG0031234
23:00  Going as planned. Next message at the end.
23:12  Finished. The shop is available again. Problems? Please call the service desk.
```

## Call for the evening

One link for everybody, in the change and in the calendar entry. If possible a phone number too, in case the network is being worked on. For technical work, a second call helps, so that questions from management don't interrupt.

## Sources

- [Set up notifications](https://www.servicenow.com/docs/r/it-service-management/change-management/configure-state-change-notifications.html)

## See also

- [Maintenance Window Planning](../planning/index.md)
- [Incident Communications](../../incident-management/communications/index.md)
