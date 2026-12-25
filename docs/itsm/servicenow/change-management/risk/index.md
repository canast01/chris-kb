---
tags:
  - servicenow
  - change-management
description: "Change risk assessment: score impact and likelihood, what the result means, questions that uncover risks, how to lower them, and how ServiceNow calculates risk."
---
# Change Risk Assessment

<div class="kb-summary">
How bad would it be, and how likely is it? Two numbers that decide how carefully a change has to be prepared.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

i: "Impact\n1 to 5"
l: "Likelihood\n1 to 5"
s: "Score =\nimpact × likelihood"
m: "Lower the risk"
a: "Approval that\nfits the rest"

i -> s
l -> s
s -> m -> a
```

## Give two numbers

| | Impact: if it goes wrong … | Likelihood: how sure are we? |
|---|---|---|
| **1** | nobody notices | Done often, always worked |
| **2** | a small team can't work for a while | Done before, similar system |
| **3** | several teams are affected | Tested, but something is different here |
| **4** | an important service is down | First time, little tested |
| **5** | many services are down, or data is lost | Not tested, or can't be tested |

| Score | Risk | What's needed |
|---|---|---|
| 1 to 4 | Low | Plan and way back. Perhaps a [standard change](../standard-changes/index.md) |
| 5 to 9 | Medium | Test beforehand, second person looks at the plan |
| 10 to 25 | High | Tested way back, vendor informed, owner of the service agrees |

**With impact 5, the risk is never low**, even if the likelihood is 1. Treat it as at least medium.

Who approves then: [Change Approval](../change-approval/index.md).

## Questions that uncover risks

- What depends on it that isn't in the plan? Look at the relationships in the [CMDB](../../asset-inventory/cmdb/index.md).
- **Is there a point of no return?** Which step is it, and when?
- How long does the way back take, and does it fit in the window?
- When was this device last restarted? After 900 days, a restart itself is a risk.
- Does somebody depend on one person? What if they're ill?
- Can data be lost? When was a restore last tested?
- Does the second node really carry the load alone?
- Are we changing the way we get in ourselves, such as VPN or sign-in?

## Lower the risk

| Risk | What helps |
|---|---|
| Many are affected at once | First one, then some, then all |
| Unknown side effects | Same change on a test system, with real data volume |
| We lock ourselves out | Second way in, automatic way back |
| Takes too long | Prepare everything possible beforehand. Fixed time for the decision to go back |
| Only one person knows how | Second person does it, the expert watches |
| Vendor's product | Open a case beforehand, with number and time |

Then score again. What's left is the risk that somebody has to accept, **by name, in the change**.

## In ServiceNow

| Way | How | Note |
|---|---|---|
| **Risk Calculator** | Rules, for example by importance of the service | On from the start |
| **Risk Assessment** | Questions with weights, answered by the requester | Plugin that must be turned on |

If both are used, the **higher** value counts. Set up questions under **Change** → **Administration** → **Risk Assessments** (role `itil_admin`). Five good questions are better than twenty that everybody clicks through.

After a failed change, look at its risk. If it was *Low*, a question is missing.

## Sources

- [Calculate risk](https://www.servicenow.com/docs/r/it-service-management/change-management/c_RskAsmtCalc.html)
- [Define a risk assessment](https://www.servicenow.com/docs/r/it-service-management/change-management/t_DefineARiskAssessment.html)
- [Risk Calculator](https://www.servicenow.com/docs/r/it-service-management/change-management/r_ChangeRiskCalculator.html)

## See also

- [Backout Plan](../backout-plan/index.md)
- [Change Approval Process](../change-approval/index.md)
