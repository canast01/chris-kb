---
tags:
  - dell
description: "Where Dell AIOps gives advice: recommended remediation for health issues, recommended updates, and Optimize."
---
# Dell AIOps: Actionable Recommendations and Implementation Tracking

<div class="kb-summary">
Where Dell AIOps gives advice: recommended remediation for health issues, recommended updates, and Optimize.

*Applies to: Dell AIOps*
</div>

```d2
direction: right

recommended_remediation_for_health_i: "Recommended remediation for health issues" {shape: rectangle}
recommended_updates: "Recommended updates" {shape: rectangle}
optimize: "Optimize" {shape: rectangle}
working_through_the_advice: "Working through the advice" {shape: rectangle}
common_issues: "Common issues" {shape: rectangle}

recommended_remediation_for_health_i -> recommended_updates
recommended_updates -> optimize
optimize -> working_through_the_advice
working_through_the_advice -> common_issues
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). Dell AIOps has no separate
"recommendations" list to mark as implemented. Its advice comes in three places:

## Recommended remediation for health issues

Every health issue has a **recommended remediation** in its details window (**Monitor > Health Issues**, Details icon).
Fix the issue on the system, in a change window. When the system next reports, the issue goes away and the health
score (100 minus the worst issue) goes back up.

## Recommended updates

**Manage > System Updates** lists available updates in up to six tabs: Storage, Networking, HCI, Data Protection,
Server and Collector.

- The Storage tab shows each system's current version and the **recommended version** for system code, management
  software and drive firmware. Expand a row for the release summary and a link to the release notes.
- For Unity XT, **Stage to Array** downloads the recommended code to the array. You then start the upgrade in
  Unisphere at a time that suits you.
- VxRail update pre-checks and cluster updates (separately licensed) and PowerEdge firmware updates are also started
  from Dell AIOps (Resource Operator role for PowerEdge).

## Optimize

The **Optimize** menu lists **Reclaimable Storage** and relevant knowledge base articles.

## Working through the advice

1. Review **Monitor > Health Issues** weekly, worst score first.
2. For each issue, read the recommended remediation and plan the fix in your change process.
3. Check **Manage > System Updates** monthly and plan updates to the recommended versions.
4. After a fix, check that the issue is gone and the score has recovered.

## Common issues

| Issue | Likely cause | Fix |
|---|---|---|
| Issue still listed after the fix | The system hasn't reported since, or the fix didn't apply | Check on the system, then wait for its next upload |
| Remediation steps don't match the current UI | Product UI changed | Follow the system's current documentation; ask Dell support if unsure |
| No health score yet | System added recently (blue dash) | Wait for its first data |
