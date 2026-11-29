---
tags:
  - architecture
  - netapp
description: "How to choose Keystone service levels, name volumes and plan capacity."
---
# Keystone — Standards

<div class="kb-summary">
How to choose Keystone service levels, name volumes and plan capacity.

*Applies to: Keystone STaaS*
</div>
![Keystone — Standards](../../../../../assets/storage-netapp-keystone-architecture-design-standards.svg)

## Service Level Selection

- Compare your latency, throughput, IOPS and protocol needs with the
  [current targets](../../service-levels/). IOPS and throughput are separate targets, so don't plan to reach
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

---

## See also

- [Keystone — How It Works](../how-it-works/)
- [Keystone — Integrations](../integrations/)
