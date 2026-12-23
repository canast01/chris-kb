---
tags:
  - azure
  - security
description: "Azure Secure Score: how it's calculated, the old and the new score, which points bring the most, exceptions with a reason, and the score of all subscriptions."
---
# Azure — Secure Score

<div class="kb-summary">
Secure Score is a percentage: how many of Microsoft's security recommendations have you done? It shows where to start, but it isn't a proof of security.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Recommendations"
c: "Groups with points\n(controls)"
s: "Secure Score\nin percent"
t: "Tickets for teams"

r -> c -> s
r -> t: "repair"
```

## Before you begin

- **Security Reader** to look, rights on the resource to repair it.
- There are **two** scores with different values: the classic one in the Azure portal, and the *Cloud Secure Score* in the Defender portal. The new one also considers how important a resource is. Always compare only the same one.

## How the classic one works

Recommendations are in groups, for example "Enable MFA". Each group has a maximum number of points.

- You get the points **in proportion** to healthy resources: if 8 of 10 are healthy, you get 80 % of the points.
- One resource counts as healthy only if **all** recommendations of the group are done for it. So half-finished work can bring no points.
- Recommendations marked as *Preview* don't count.

## What to do first

Don't start with the easiest points, but with what attackers use:

| Group | Points | What it means |
|---|---|---|
| Enable MFA | 10 | Second factor for people with rights |
| Secure management ports | 8 | No open SSH and RDP |
| Remediate vulnerabilities | 6 | Install updates, close gaps |
| Apply system updates | 6 | The same for the system |
| Encrypt data in transit | 4 | HTTPS, TLS 1.2 |
| Restrict unauthorized network access | 4 | Private endpoints, firewalls |

The numbers may change; the portal shows the current ones.

## With commands

```bash
az security secure-scores list --query "[].{name:displayName, now:score.current, max:score.max, percent:score.percentage}" --output table
az security secure-score-controls list --query "sort_by([].{group:displayName, now:score.current, max:score.max, open:unhealthyResourceCount}, &open)" --output table
```

All subscriptions, in **Resource Graph Explorer**:

```kusto
securityresources
| where type == "microsoft.security/securescores"
| extend percent = round(todouble(properties.score.percentage) * 100, 0)
| project subscriptionId, percent
| order by percent asc
```

What's open and serious:

```kusto
securityresources
| where type == "microsoft.security/assessments"
| where properties.status.code == "Unhealthy" and properties.metadata.severity == "High"
| summarize Resources = count() by tostring(properties.displayName)
| order by Resources desc
```

## Repair

Open the recommendation. **Fix** changes the resources directly; look at the script first and test it with one resource. **Deny** or **Enforce** creates a policy, so that the same mistake can't happen again. That's worth more than the repair.

Give each open point an owner and a date: **Assign owner** (*governance rules*, in paid plans).

## Exceptions

Sometimes a recommendation doesn't fit. Then don't leave it open, and don't ignore it, but use **Exempt**:

| Reason | Means |
|---|---|
| Mitigated | Solved in another way, for example with another product |
| Waiver | Risk is accepted |

In both cases the resource counts as *Not applicable* and no longer affects the score.

Always with an **end date** and a name. Look through them every six months. A score of 95 % with 200 exceptions is worse than an honest 70 %.

## Which score is good?

There's no fixed number. The **direction** is important: is it higher than three months ago? If it falls suddenly, there are usually new resources or new recommendations. A high score doesn't mean that nobody can break in.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Repaired, but no new points | Next check comes in up to 24 hours, or another recommendation of the group is open | Wait, look at the whole group |
| Score is different in two portals | Two different models | Choose one for the report |
| Score falls without a change | New recommendation, preview has ended | Look at the release notes |

## Sources

- [Secure Score](https://learn.microsoft.com/azure/defender-for-cloud/secure-score-security-controls)
- [Exceptions](https://learn.microsoft.com/azure/defender-for-cloud/exempt-resource)
- [Release notes](https://learn.microsoft.com/azure/defender-for-cloud/release-notes)

## See also

- [Defender for Cloud](../defender-for-cloud/index.md)
- [Hardening](../hardening/index.md)
