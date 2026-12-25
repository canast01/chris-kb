---
tags:
  - servicenow
  - incident-management
description: "Business impact during an incident: four questions, use the CMDB to find affected services, SLA time left, costs per hour, and duties to report."
---
# Business Impact Assessment

<div class="kb-summary">
What does the failure mean for the company? With that you decide who has to know and what comes first.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

s: "Failed system"
d: "What depends\non it?"
u: "Who can't work?"
t: "How long until\nit really hurts?"
i: "Impact and\nurgency"

s -> d -> u -> t -> i
```

## Four questions

| Question | How to find out |
|---|---|
| **Who** can't work? | Number of users, places, customers or only inside? |
| **What** is stuck? | Orders, payments, production, phone? Is there a way with paper? |
| **How long** can they hold out? | Ask the owner of the service, don't guess |
| **Is data in danger?** | Lost, wrong, or seen by others? |

After 15 minutes, a rough answer is enough. *About 200 people in sales, no orders since 9:40* helps more than an exact number in an hour.

Translate it into the fields:

| Situation | Impact |
|---|---|
| Whole company, or customers | 1 - High |
| One department or place | 2 - Medium |
| One or a few people | 3 - Low |

## What depends on it?

Open the configuration item in ServiceNow and look at the **dependency view**. Ask in both directions:

- *What needs this server?* Shows who's affected.
- *What does this server need?* Shows where the cause could be.

If something is missing on the map, note it for the [CMDB](../../asset-inventory/cmdb/index.md) and correct it afterward.

## How much time does the SLA leave?

In the incident: related list **Task SLAs**.

| Column | Means |
|---|---|
| **Stage** | In progress, Paused, Completed, Cancelled |
| **Business time left** | Only counts time in the agreed schedule |
| **Breach time** | Then it's too late |

- Usually there are two: one for the **response** and one for the **resolution**.
- With *On Hold*, the clock often stops. That depends on the SLA definition. **Don't use it to make the numbers look better.**
- If no SLA is there, its conditions don't fit. Often the configuration item is missing.

An SLA about to break doesn't make an incident more important, but the right people should know.

## What does it cost?

A rough number helps with decisions, such as calling the vendor at night:

```text
People who can't work   200
x share of their work    50 %
x cost per hour          60
= 6,000 per hour, plus lost orders: 40 per hour x 85 = 3,400
```

## Duties to report

If personal data may be affected, **inform data protection and legal at once**, not after it's solved. In the EU, the data protection authority must usually be informed within **72 hours** after it's known (GDPR, Article 33). Other rules can apply for banks, energy, health or listed companies. Let legal decide that, not IT.

## Sources

- [Task SLA](https://www.servicenow.com/docs/r/it-service-management/service-level-management/r_TaskSLATable.html)
- [SLA conditions](https://www.servicenow.com/docs/r/it-service-management/service-level-management/c_SLAConditions.html)
- [GDPR, Article 33](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng)

## See also

- [Incident Triage](../triage/index.md)
- [Incident Communications](../communications/index.md)
