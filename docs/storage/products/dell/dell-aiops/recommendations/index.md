---
tags:
  - dell
description: "Where Dell AIOps gives advice: fixes for health issues, recommended updates, Optimize, and AI Recommendations, which can make changes."
---
# Dell AIOps: Actionable Recommendations and Implementation Tracking

<div class="kb-summary">
Where Dell AIOps gives advice: fixes for health issues, recommended updates, Optimize, and AI Recommendations.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
h: "Health issues: how to fix each one"
u: "System Updates: recommended versions"
o: "Optimize: storage to get back"
c: "Your change process"
s: "Fix on the system"
k: "Issue gone? Score back up?" {shape: diamond}
h -> c: "weekly"
u -> c: "monthly"
o -> c
c -> s -> k
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026).

!!! warning "This page used to say that Dell AIOps can only give advice"
    That's no longer true. **AI Recommendations** can change a system after you confirm. See [below](#ai-recommendations).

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

## AI Recommendations

New in the September 2026 edition of Dell's paper, as part of **Dell Automation Platform**. You ask questions in a chat, and it can carry out three jobs after you confirm:

| Job | What it does | Know this |
|---|---|---|
| **Reclaim Storage** | Finds unused volumes and **deletes** the ones you select | "Unused" is only what the tool sees. Check with the owner, and check the backup and any legal hold first |
| **System Updates** | Installs available updates on the systems you select | Do it in an approved change window |
| **Cluster Resize** | Adds capacity to Dell Private Cloud clusters on VMware | Check the cost and the change approval |

- The first two are for **PowerStore**. Changes there need an **Authorized Access Account** for each system
- You see a confirmation first, and a summary afterwards. **You're responsible for checking what it's about to do**
- Limit who has these rights. Roles can cover all systems or only selected ones

The advice in the last column is general safety guidance.

## Working through the advice

1. Review **Monitor > Health Issues** weekly, worst score first.
2. For each issue, read the recommended remediation and plan the fix in your change process.
3. Check **Manage > System Updates** monthly and plan updates to the recommended versions.
4. After a fix, check that the issue is gone **and** check the system itself. A better score alone isn't proof.

## Common issues

| Issue | Likely cause | Fix |
|---|---|---|
| Issue still listed after the fix | The system hasn't reported since, or the fix didn't apply | Check on the system, then wait for its next upload |
| Remediation steps don't match the current UI | Product UI changed | Follow the system's current documentation; ask Dell support if unsure |
| No health score yet | System added recently (blue dash) | Wait for its first data |
| The same issue keeps coming back | The cause wasn't fixed, only the symptom | Check the change on the system, then ask Dell |
