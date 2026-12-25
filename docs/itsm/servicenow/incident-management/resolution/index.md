---
tags:
  - servicenow
  - incident-management
description: "Resolve an incident in ServiceNow: fix or workaround, resolution notes that help others, automatic closing, reopening, and when a problem is needed."
---
# Incident Resolution

<div class="kb-summary">
The service runs again. Now confirm it, write it down so that others find it, and hand the cause over to a problem.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

f: "Service runs again"
c: "User confirms"
r: "Resolved, with\ncause and fix"
p: "Problem, if the\ncause is open"
x: "Closed\nafter 7 days"

f -> c -> r -> x
r -> p
r -> f: "reopened"
```

## Restore first

- **The fastest safe way counts**, not the most beautiful one: go back, switch over, restart.
- Save logs and state **before** a restart.
- One thing at a time, and look after each.
- For a risky step, a second person looks along. If it changes something in production: [emergency change](../../change-management/emergency-change/index.md).

## Fix or workaround?

| | Incident | And then |
|---|---|---|
| Cause is gone | Resolve | Done |
| Workaround: service runs, cause is still there | **Resolve too** | Create a **problem**, or connect an existing one |
| Only partly better | Leave open, lower the impact | Go on |

An incident is about the service, not the cause. If you leave it open for weeks because of the cause, nobody sees anymore what's really broken.

**Create a problem:** open the incident → menu in the header → **Create Problem**. Under **Workaround**, enter what helped. With **Communicate Workaround**, all connected incidents get it.

## Resolve

Under **Resolution Information**: **Resolution code** and **Resolution notes**.

| Doesn't help | Helps |
|---|---|
| *Fixed* | *Sign-in failed because the certificate of sso.example.com had expired. New one installed, service restarted. Problem PRB0004001: automatic renewal* |
| *User error* | *Account was locked: old password on the phone. Updated there* |

Think: which words will the next person search for? If it's worth it, create a knowledge article.

## What happens then

- The caller gets a mail and can reopen it: **Reopen incident**. It goes back to *In Progress*.
- As standard, it's **closed automatically after 7 days**. Major incidents aren't.
- A closed incident can't be reopened. Create a new one and connect it.
- If you've asked the caller something and hear nothing, ServiceNow can remind them and then resolve it by itself.

## Watch

| Priority | How long |
|---|---|
| Critical | 2 hours actively, then until the next evening. On-call knows about it |
| High | 1 hour, then look again the next morning |
| Others | The caller will tell you |

## When is an analysis needed?

- Every critical incident, every data loss
- The same thing for the third time
- Nobody knows why it works again. **That's the most dangerous case**

Template: [Root Cause Analysis](../../templates/rca-template/index.md).

## Sources

- [Resolve and close](https://www.servicenow.com/docs/r/it-service-management/incident-management/resolve-and-close-an-incident.html)
- [Automatic closing](https://www.servicenow.com/docs/r/it-service-management/incident-management/configure-incident-auto-close.html)
- [Reopen](https://www.servicenow.com/docs/r/it-service-management/incident-management/reopening-incident.html)
- [Communicate a workaround](https://www.servicenow.com/docs/r/it-service-management/problem-management/communicate-workaround.html)

## See also

- [Incident Triage](../triage/index.md)
- [Change Closeout](../../change-management/closeout/index.md)
