---
tags:
  - netapp
  - operations
description: "How to review Keystone usage, request changes, plan maintenance and open a case."
---
# Keystone — Procedures

<div class="kb-summary">
How to review Keystone usage, request changes, plan maintenance and open a case.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

check_usage: "Check usage" {shape: rectangle}
get_approval: "Get approval" {shape: rectangle}
make_the_change: "Make the change" {shape: rectangle}
check_the_results: "Check the results" {shape: rectangle}

check_usage -> get_approval
get_approval -> make_the_change
make_the_change -> check_the_results
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Daily Checks

Use [Health Checks](../health-checks/).

## Change Readiness

- [ ] The change is approved, and you have a rollback plan
- [ ] You know who does each task: your team, NetApp or your partner
- [ ] Data owners have a separate backup that's been restored and checked
- [ ] You've saved the current usage, committed capacity and Collector health
- [ ] You know how new volumes, clones or replicas will affect your bill
- [ ] NetApp knows about any work that could stop usage collection

Before you remove a volume, use the
[safety checklist](../architecture/design-standards.md). **Don't delete snapshots just to reduce your
bill.**

## Maintenance Window

1. Save the current health, usage and settings.
2. Tell NetApp if usage collection could stop.
3. Follow the steps for that system. Make Collector changes in `keystone-collector-tui`,
   and **don't use the old service commands**.
4. If an ONTAP or Unified Manager address or account changes, update the Collector to match.
5. Run the [health checks](../health-checks/) again and wait for a successful upload.
6. Ask NetApp to check any gap in the usage data.

## Post-Change Validation

- [ ] Applications and storage are working normally
- [ ] The Collector returns `200`, and new uploads returned `201 Created`
- [ ] Every expected subscription shows new usage
- [ ] Any change in usage is expected

## Generate a Consumption Report

1. In NetApp Console, open the subscription's **Consumption trend** tab, or use **General >
   Keystone Subscriptions > Consumption Trend** in Digital Advisor.
2. Choose the same dates as the invoice. To compare burst charges, choose **Accrued burst**
   in Console or **Invoiced Accrued Burst** in Digital Advisor.
3. Save the results and check for gaps in the data.
4. Check the report for private details before you share it.

Source: [usage trends](https://docs.netapp.com/us-en/keystone-staas/integrations/consumption-tab.html). For large volumes or billing
problems, see [Usage Reporting](../../usage-reporting/).

## Request a Capacity Increase

1. Check usage, growth and your burst charges.
2. Check the end date. Increases aren't allowed in the **last 90 days** unless you're
   renewing.
3. Contact your KSM or partner. NetApp says changing committed capacity in NetApp Console
   is **currently unavailable**.
4. Get the cost, minimum amount, delivery date and any hardware work in writing.
5. When it's done, check the new capacity on the dashboard and your next invoice.

Sources: [capacity rules](https://docs.netapp.com/us-en/keystone-staas/concepts/capacity-requirements.html),
[known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html)

## Raise a Keystone Service Ticket

Follow [Vendor Support](../../vendor-support/). For urgent problems, **call NetApp**.

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [Keystone — Health Checks](../health-checks/)
- [Keystone — CLI Reference](../cli-reference/)
