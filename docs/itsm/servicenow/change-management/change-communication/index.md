---
tags:
  - servicenow
  - change-management
description: "Change communication: who to inform and when, message templates for announcement, start, finish, delay and rollback, and automatic notifications in ServiceNow."
---
# Change Communication

<div class="kb-summary">
Who has to know what, and when. With texts you can copy, for before, during and after a change.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

a: "Announce"
r: "Remind"
s: "Start"
e: "Finished"
b: "Rolled back"

a -> r -> s
s -> e: "worked"
s -> b: "didn't work"
```

## Who and when

| Who | Announce | Remind | During | After |
|---|---|---|---|---|
| Users of the service | 5 working days before | 1 day before | Only if it takes longer | Yes |
| Service desk | 5 working days before | On the day | Yes | Yes |
| Owner of the service | At planning | 1 day before | Yes | Yes |
| On-call and monitoring | On the day | | Yes | Yes |
| Neighbor teams | At planning | 1 day before | If something fails | Yes |

The days are a proposal. For an emergency change, one message at the start and one at the end are enough.

## Texts

Write what the **reader** notices, not what you do technically.

**Announcement**

```text
Subject: [Planned] Online shop not available, Saturday, January 16, 22:00–23:30 CET

What you will notice:  You can't open the shop. Orders before that aren't lost.
Why:                   We're installing a new database version.
What you have to do:   Nothing. Please finish open orders before 22:00.
Questions:             Service desk, phone …
Change:                CHG0031234
```

**Finished**

```text
Subject: [Finished] Online shop is available again

The work was finished at 23:10 CET. Everything has been tested.
If something doesn't work, call the service desk and mention CHG0031234.
```

**It takes longer**

```text
Subject: [Delay] Online shop: longer until about 01:00 CET

Copying the data takes longer than planned. No data is lost.
Next message: 00:30 CET, even if there's nothing new.
```

**Rolled back**

```text
Subject: [Rolled back] Online shop runs again with the old version

We stopped the change at 23:20 CET because a test failed. The shop runs as before.
You'll get a new date in time.
```

## Rules

- Always write the **time zone**, and the day of the week.
- Say when the next message comes, and keep to it.
- No names of servers or addresses in messages to everybody. That helps attackers.
- One sender and one place, such as a status page. Not three channels with different texts.
- If the mail server itself is changed, choose another way.

## In ServiceNow

- ServiceNow can send mails to the person who requested the change when its state becomes **Scheduled**, **Implement**, **Review** or **Canceled**.
- People in the **Watch list** get updates of the record. For large groups, a separate message is better.
- *Additional comments* can be seen by the requester. *Work notes* are for the team only. **Look twice before you write.**

## Sources

- [States and mails](https://www.servicenow.com/docs/r/it-service-management/change-management/c_ChangeStateModel.html)
- [Set up notifications](https://www.servicenow.com/docs/r/it-service-management/change-management/configure-state-change-notifications.html)

## See also

- [Maintenance Windows — Communications](../../maintenance-windows/communications/index.md)
- [Incident Communications](../../incident-management/communications/index.md)
