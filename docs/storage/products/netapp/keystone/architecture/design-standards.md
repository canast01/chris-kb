---
tags:
  - architecture
  - netapp
description: "Choose Keystone service levels, name volumes, plan capacity, record the owner of a volume and retire volumes safely."
---
# NetApp Keystone — Design Standards

<div class="kb-summary">
Choose service levels, plan capacity, and retire volumes safely.

*Applies to: NetApp Keystone STaaS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Choose a\nservice level"
b: "2. Write down\nthe owner"
c: "3. Set alerts\nfor usage"
e: "4. Check each\ninvoice"
a -> b -> c -> e
```
## Before you begin

- **Agreement:** your Keystone agreement decides what applies to you
- **Access:** use your own account, with only the access that you need
- **Changes:** get approval, and ask your Keystone Success Manager (KSM) or partner
- **Testing:** the steps follow NetApp's guides, but **weren't run on a real Keystone system**

## Service Level Selection

- Compare your latency, throughput, IOPS and protocol needs with the
  [current targets](../service-levels/index.md). IOPS and throughput are separate targets, so don't plan to reach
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

Official help: [NetApp, volume modify](https://docs.netapp.com/us-en/ontap-cli/volume-modify.html).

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

## See also

- [How It Works](how-it-works.md)
- [Integrations](integrations.md)
- [Service Levels](../service-levels/index.md)
