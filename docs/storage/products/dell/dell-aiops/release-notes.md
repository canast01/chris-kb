---
tags:
  - dell
description: "What changed in Dell AIOps (formerly CloudIQ), with dates from Dell's own white paper, and which parts you update yourself."
---
# Dell AIOps — Release Notes

<div class="kb-summary">
What changed in Dell AIOps, with dates, and which parts you update yourself.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: right
a: "CloudIQ"
b: "2024: APEX AIOps\nInfrastructure Observability"
c: "2025: Dell AIOps"
d: "2026: AI Recommendations"
a -> b -> c -> d
```

## Before you begin

Dell runs the service and adds features all the time, so **there's no version to install**. To see what's new, select the new-features icon on the top menu bar.

## What changed

The dates are those of Dell's white paper H15691, so a feature may have arrived a little earlier.

| Date | What changed | What to do |
|---|---|---|
| September 2026 | **AI Recommendations** added. AIOps Assistant removed from the paper | Decide who may use it: [it can change systems](recommendations/index.md#ai-recommendations) |
| January 2026 | Application Observability removed from the paper | Check with Dell if you used it |
| October 2025 | Renamed **Dell AIOps**. Converged systems and VxBlock removed | Update your bookmarks and firewall rules to `aiops.dell.com` |
| August 2024 | Renamed APEX AIOps Infrastructure Observability. SSO groups, ransomware incidents and cybersecurity webhooks added | Consider SSO groups for roles |
| October 2023 | Single sign-on, carbon footprint, Service Requests and PowerFlex alerts added | Set up single sign-on |
| July 2022 | REST API and Secure Connect Gateway support added. The Advanced role became DevOps | Nothing now |

The old CloudIQ page listed versions 2022.4 to 2024.4. We couldn't find them in any Dell document, so they were removed.

## Parts you update yourself

| Part | Where to see its version |
|---|---|
| Collector | **Manage > System Updates > Collector** |
| Gateway | Its own web page. See [Gateway operations](../secure-connect-gateway/operations/index.md) |
| Scripts that use the REST API | Dell's API reference. This site's checked calls use guide version 1.1.0 |

## See also

- [Lifecycle](lifecycle/index.md)
- [Dell AIOps — Overview](index.md)
