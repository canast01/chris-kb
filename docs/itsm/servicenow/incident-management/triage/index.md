---
tags:
  - servicenow
  - incident-management
description: "Incident triage in 15 minutes: seven questions, priority from impact and urgency as ServiceNow calculates it, what to write down, and when to get help at once."
---
# Incident Triage

<div class="kb-summary">
The first 15 minutes. You don't have to solve it yet: find out what it is, how bad it is, and who takes it.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

r: "Message comes in"
k: "Already known?"
c: "Connect it with the\nexisting incident"
s: "Attack or data loss?"
x: "Security team, at once"
p: "Impact and urgency"
m: "Many affected or\nimportant service?"
j: "Propose a\nmajor incident"
g: "Assign to the\nright group"

r -> k
k -> c: "yes"
k -> s: "no"
s -> x: "yes"
s -> p: "no"
p -> m
m -> j: "yes"
m -> g: "no"
```

## Seven questions

1. **What** doesn't work? Exact error text, picture.
2. **Since when?** Did it ever work?
3. **Who** is affected: one, one office, all?
4. **What still works?** Another browser, network, account?
5. **What was changed?** Look at the changes of the last 24 hours, also for neighboring systems.
6. **Is there already an incident** or a known error?
7. **Is somebody waiting** for something with a deadline, such as payroll?

Question 5 finds the cause surprisingly often. In ServiceNow: **Change** → **All**, filter by *Actual start*, or look at the configuration item.

## Priority

You choose **impact** and **urgency**; ServiceNow calculates the priority. As delivered:

| Impact ↓ / urgency → | 1 - High | 2 - Medium | 3 - Low |
|---|---|---|---|
| **1 - High** | 1 - Critical | 2 - High | 3 - Moderate |
| **2 - Medium** | 2 - High | 3 - Moderate | 4 - Low |
| **3 - Low** | 3 - Moderate | 4 - Low | 4 - Low |

- **Impact:** how many people or how important is the service?
- **Urgency:** how long can it wait?

Example: printer of the shipping department is broken. Impact *3 - Low*, but trucks are waiting: urgency *1 - High*. Result: *3 - Moderate*.

**If you're not sure, go one higher** and lower it later. An administrator can change the table under **System Policy** → **Rules** → **Priority Lookup Rules**.

## Write this down

| Field | Content |
|---|---|
| **Short description** | What the user notices: *Sign-in to the shop shows error 502* |
| **Configuration item** | The service or server. Often decides which SLA counts and who gets it |
| **Impact, urgency** | As above |
| **Description** | Answers to the seven questions |
| **Work notes** | What you've checked, also what it was **not** |
| **Assignment group** | A group, not only a person who may be on vacation |

Create the incident **before** you start to search. Otherwise the time is missing, and a second person starts from zero.

## First look

- Is monitoring red? Also for network, DNS, sign-in, storage?
- Does it work for you? From another network?
- Is the server reachable, disk full, service running?
- Has a certificate or password expired?

## When to get help at once

- Critical or suspicion of an attack
- **20 minutes without a new idea**
- More than one system is affected
- You'd have to do something you've never done before

How: [Escalation](../escalation/index.md).

## Sources

- [Priority rules](https://www.servicenow.com/docs/r/it-service-management/incident-management/def-prio-lookup-rules.html)
- [States](https://www.servicenow.com/docs/r/it-service-management/incident-management/c_IncidentManagementStateModel.html)
- [Major incidents](https://www.servicenow.com/docs/r/it-service-management/incident-management/major-incident-management.html)

## See also

- [Business Impact Assessment](../impact/index.md)
- [Incident Templates](../../templates/incident-templates/index.md)
