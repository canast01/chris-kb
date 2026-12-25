---
tags:
  - servicenow
  - change-management
description: "Release management: kinds of releases, phases, go or no-go, ways to roll out with less risk, and how a release and its changes are connected in ServiceNow."
---
# Release Management

<div class="kb-summary">
A release bundles several changes that belong together. This page shows how to plan it and when to stop it.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

p: "Plan:\nwhat's in it"
b: "Build\nand test"
g: "Go or no-go"
r: "Roll out:\nfew, then all"
s: "Support for\nthe first days"

p -> b -> g -> r -> s
g -> b: "no"
r -> b: "stopped"
```

## Release or change?

| | Release | Change |
|---|---|---|
| Question | **What** do users get, and when? | **How** does it get to production, with what risk? |
| Contains | Several features and corrections | One technical step |
| Example | Version 5 of the shop | Update the database for it |

A release has at least one change. Small teams with automatic deployments often need only changes.

## Kinds

| Kind | Example | Usual rhythm |
|---|---|---|
| Large | New version, new structure | 1 to 4 times a year |
| Small | Corrections, small additions | Each month, or more often |
| Urgent | Security hole | At once, as an [emergency change](../emergency-change/index.md) |

**Small and often is safer than large and rare.** With few changes, you find the cause of an error quickly.

## Phases

1. **Plan.** Content, date, who depends on it? From an agreed day on, nothing new is added.
2. **Build and test.** The same package goes through all systems. Don't build it again for production.
3. **Prepare.** Changes, texts for users, training for the service desk, way back.
4. **Go or no-go.** One or two days before.
5. **Roll out.**
6. **Accompany.** The team is available for the first days and looks at the incidents daily.

## Go or no-go

- [ ] No open error that stops people from working
- [ ] Tested by somebody from the department
- [ ] Way back is tested, also for the **data**
- [ ] Load test, if more users are expected
- [ ] Service desk knows what's new and what's known not to work
- [ ] Everybody needed is there in the first days
- [ ] All changes are approved, no freeze period

**One person decides.** Write down open points, with the reason why it still goes ahead.

## Roll out with less risk

| Way | How | Suits |
|---|---|---|
| One after another (*rolling*) | Replace one server after the other | Several equal servers |
| Two environments (*blue/green*) | New one next to the old one, then switch over | Fast way back needed |
| Few first (*canary*) | 5 % of users, watch, then more | Many users, good monitoring |
| Switch in the program (*feature flag*) | Installed but off | New features |

For all of them: the **database** must work with the old and the new version during that time.

## In ServiceNow

*Release Management* has its own records: product, release, features and tasks. Connect the changes to the release. If you plan in Jira or Azure DevOps, don't do it twice; a link in the change is enough.

## Sources

- [Change types](https://www.servicenow.com/docs/r/it-service-management/change-management/change-types.html)
- [Google: Canarying releases](https://sre.google/workbook/canarying-releases/)

## See also

- [Deployment Procedure](../deployment-procedure/index.md)
- [Change Validation](../change-validation/index.md)
