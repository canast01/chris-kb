---
tags:
  - dell
description: "Set up Dell AIOps so that it helps your team: what you need, tags and names, how fast to react to a health score, who gets alerts, and a checklist."
---
# Dell AIOps — Design Standards

<div class="kb-summary">
How to set up Dell AIOps for a team: names, tags, reaction times and alerts.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
score: "Health score" {
  grid-columns: 2
  p: "Poor, 0 to 70:\nact today"
  f: "Fair, 71 to 94:\nthis week"
  g: "Good, 95 to 100:\nnothing to do"
  n: "Gray: fix the\nconnection today"
}
```
These are suggestions for a team, and not rules from Dell.

!!! danger "The score alone doesn't say how urgent a fault is"
    Look at the alerts, the health issues and what is affected too. A serious fault needs action straight away, **whatever the score**.

## What You Need

| What | Detail |
|---|---|
| Contract | ProSupport or higher. Dell AIOps is included. Some features cost extra, such as VxRail cluster updates |
| Connection | Through the secure connect gateway. VMware and switches use the Dell AIOps Collector |
| Supported systems | See the table in Dell's paper, with the lowest versions |
| Roles | Admin or Standard for each user. DevOps for webhooks and the API |

## System Tagging

Tag each system in **Admin > Tags**. Then filters and reports work.

| Tag | Example |
|---|---|
| `site` | `dc1`, `dc2`, `dr` |
| `environment` | `prod`, `dev` |
| `tier` | `tier1`, `tier2` |

## Names

| Thing | Suggestion |
|---|---|
| System | the same name as in its own tool |
| API key | `svc-aiops-<purpose>` |
| Webhook | `<tool>-<purpose>` |

Make an API key for a **tool**, not for a person. If someone leaves, your monitoring must go on.

## How Fast to React

Dell AIOps takes 100 and subtracts the **worst** issue.

| Score | What to do |
|---|---|
| **Poor**, 0 to 70 | Ticket today. Fix it in the next window, or as an emergency |
| **Fair**, 71 to 94 | Look at it in the weekly meeting |
| **Good**, 95 to 100 | Nothing |
| **Gray** | No connection. Fix that today, because you can't trust the score |

Capacity that says **Imminent** or **Full** is like Poor. *Within a week* is like Fair.

Can't fix a Poor one in time? Write down why, and until when. Look at it each week.

## Who Gets Alerts

| Who | How |
|---|---|
| People on call | Each one subscribes in **Admin > Settings > Notifications** |
| Team channel, paging, tickets | a webhook. See [Integrations](integrations.md) |
| Everyone else | a daily or weekly summary |

There are **no shared rules** for e-mail. So write down who gets what, and check the list when someone leaves. You confirm alerts on the **system itself**, not in Dell AIOps.

## Fixing Something

A fix changes a production system. So use your normal change process: system, issue, Dell's advice, risk, approval. Close it when the score is good again after the next upload.

## Reports

| Report | When |
|---|---|
| Health of all systems | every week |
| Capacity | every month |
| Performance | every month |

## Checklist

- [ ] Every system is in **Monitor > Infrastructure**, with a score
- [ ] Systems have tags
- [ ] People on call get messages
- [ ] Each webhook passed **Test Webhook**
- [ ] Only a few people are Admin
- [ ] The weekly check is in the calendar

Source: Dell's paper *Dell AIOps: A Detailed Review* (H15691).

## See also

- [How It Works](how-it-works.md)
- [Integrations](integrations.md)
- [Deploy](../deploy/index.md)
