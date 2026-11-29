---
tags:
  - netapp
description: "How to choose Keystone service levels, name volumes, plan capacity and retire volumes safely."
---
# NetApp Keystone — Design Standards

<div class="kb-summary">
How to choose Keystone service levels, name volumes, plan capacity and retire volumes safely.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

choose_a_service_level: "Choose a service level" {shape: rectangle}
record_the_owner: "Record the owner" {shape: rectangle}
set_usage_alerts: "Set usage alerts" {shape: rectangle}
review_each_invoice: "Review each invoice" {shape: rectangle}

choose_a_service_level -> record_the_owner
record_the_owner -> set_usage_alerts
set_usage_alerts -> review_each_invoice
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Service Level Selection

- Compare your latency, throughput, IOPS and protocol needs with the
  [current targets](../service-levels/). IOPS and throughput are separate targets, so don't plan to reach
  both at once
- Record the subscription, PSL and committed capacity for each application
- Plan carefully. You can move to a **higher** PSL during the term, but **not a lower one**

## Naming Conventions

- Follow your company's naming standard
- Record each volume's owner, application and PSL, so you know who uses the capacity
- Don't change QoS policies just to match an old Keystone naming example. Ask your KSM
  which policies your subscription needs

!!! warning "Keep private details out of names and comments"
    **Remove Private Data** is on by default and removes names such as volume names from
    the Collector's usage data. Keep it on. Don't put passwords or personal details in
    names or comments. Source: [data collection](https://docs.netapp.com/us-en/keystone-staas/installation/data-collection.html)

## Capacity Management

- **Alerts:** NetApp Console bases its automatic burst alert on your burst limit. With a
  40% limit, the critical alert starts at 140% of committed capacity. Add earlier alerts
  if you need them
- **Above the limit:** NetApp flags this usage. The guides used here **don't say it's
  blocked**, so don't rely on that to control costs
- **Increases:** these aren't allowed in the last 90 days unless you're renewing. Ask your
  KSM how long an order will take
- **Snapshots:** used capacity includes them, but **don't delete snapshots just to cut
  costs**. You may need them for recovery or replication
- **Reports:** compare your usage reports with each invoice

Sources: [capacity rules](https://docs.netapp.com/us-en/keystone-staas/concepts/capacity-requirements.html),
[alert monitors](https://docs.netapp.com/us-en/keystone-staas/integrations/monitoring-alert-monitors.html),
[usage trends](https://docs.netapp.com/us-en/keystone-staas/integrations/consumption-tab.html)

## Record a volume's owner

This **replaces** the volume's current comment, so save that first:

```bash
# Save the current comment
volume show -vserver <svm> -volume <volume> -fields comment

# Replace it, then check the result
volume modify -vserver <svm> -volume <volume> -comment "app=<app> owner=<team>"
volume show -vserver <svm> -volume <volume> -fields comment
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-modify.html
```

## Retire a volume

!!! danger "Don't use the old cleanup steps"
    They used `-force` to delete **every snapshot and then the volume**. Their only check
    was whether clients were using it. There are no delete commands here, because the
    right steps depend on how the volume is used and protected.

Before anyone deletes a volume, confirm all of these:

- [ ] The data owner has approved it **in writing**, using the cluster, SVM and volume names
- [ ] There are no legal holds, retention rules or SnapLock settings that prevent it
- [ ] No clients, LUNs, namespaces, shares, exports or applications use it
- [ ] No FlexClone volumes depend on it
- [ ] SnapMirror, SVM disaster recovery and backup tools no longer need it or its snapshots
- [ ] A separate copy has been **restored and checked**, or the owner has confirmed in
      writing that the data isn't needed
- [ ] Another administrator has checked the volume name and the deletion steps

Use NetApp's steps for your ONTAP version. If any check is unclear, **stop and ask**.
Deleting a volume may lower your usage, but **it doesn't lower your committed capacity**.

---

## See also

- [Keystone — Service Levels](../service-levels/)
- [Keystone — Lifecycle](../lifecycle/)
