---
tags:
  - dell
description: "Suggested team standards for Dell AIOps: tags, response times by health score, alert routing, change management and reporting."
---
# Dell AIOps Standards

<div class="kb-summary">
Suggested team standards for Dell AIOps: tags, response times by health score, alert routing, change management and reporting.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
s: "Health score" {shape: diamond}
p: "Poor, 0 to 70: ticket today"
f: "Fair, 71 to 94: weekly queue"
g: "Good, 95 to 100: nothing to do"
n: "Gray: fix the connection today"
c: "Normal change process"
s -> p
s -> f
s -> g
s -> n
p -> c
f -> c
```

These are suggested team standards. The product facts they rely on are from Dell white paper "Dell AIOps: A Detailed
Review" (H15691). Dell AIOps has no sensitivity settings, threshold rules or shared notification rules.

!!! danger "Don't use the score alone to decide how urgent a fault is"
    An old CloudIQ table said a score of 60 to 70 could wait 48 hours. Dell calls that **Poor**. Judge each fault by its alerts, health issues and impact. A serious fault needs action straight away, **whatever the score**.

## System tagging

Tag every system in **Admin > Tags** so filters and reports work. Suggested keys:

| Tag | Example values |
|---|---|
| `site` | `dc1`, `dc2`, `dr` |
| `environment` | `prod`, `non-prod`, `dev` |
| `tier` | `tier1`, `tier2`, `tier3` |

## Names

| Thing | Suggestion | Example |
|---|---|---|
| System | The same name as in the system's own tool | `lon01-powermax-001` |
| API key | `svc-aiops-<purpose>` | `svc-aiops-monitoring` |
| Webhook | `<tool>-<purpose>` | `servicenow-incidents` |

Create API keys for a tool, not for a person. Someone who leaves shouldn't break your monitoring.

## Response times by health score

Dell AIOps scores each system 100 minus its worst issue. Suggested response times:

| Score | Meaning | Suggested response |
|---|---|---|
| Poor (0 to 70) | Serious issue | Ticket the same day; act in the next change window or as an emergency change |
| Fair (71 to 94) | Issue to fix | Review in the weekly ops queue |
| Good (95 to 100) | No significant issue | None |
| Gray number | Connectivity problem | Fix connectivity the same day: the score can't be trusted |

Capacity: anything **Imminent** or **Full** on the Capacity Approaching Full tile is handled like Poor; **within a
week** like Fair.

## Alert routing

| What | How |
|---|---|
| On-call | Each on-call engineer subscribes to health change notifications in **Admin > Settings > Notifications** (email is per user) |
| Team channel or paging tool | Webhook (Health Issue Change) on the **Integrations** page, to the tool or a relay |
| ITSM tickets | Webhook to the ITSM tool |
| Everyone else | Daily or weekly digest, or the portal only |

Record which people and webhooks cover what, with an owner and a review date.

## Change management

Fixes for health issues change production systems, so they follow the normal change process: reference the system and
the health issue, include the recommended remediation and your risk assessment, get approval, act in the window, and
close the change with the health score after the next upload. Emergency changes follow the emergency process.

## Deferral

If a Poor-score issue can't be fixed in time, record why and a target date in the ticket, review it weekly, and
escalate if it is deferred twice.

## Reporting cadence

| Report (built in **Reports**) | Schedule | Owner |
|---|---|---|
| Health review (systems and scores) | Weekly | Storage ops lead |
| Capacity review (capacity tables and charts) | Monthly | Storage team and capacity planner |
| Performance review (line and anomaly charts) | Monthly | Storage ops lead |

## Configuration checklist

- [ ] Every system connected and listed under **Monitor > Infrastructure** with a score
- [ ] Systems tagged (site, environment, tier)
- [ ] On-call engineers subscribed to health change notifications
- [ ] Webhooks to the ITSM and team tools passed **Test Webhook**
- [ ] Roles reviewed: Admin limited, DevOps only where needed
- [ ] Weekly health review in the calendar
