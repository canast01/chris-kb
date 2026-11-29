---
tags:
  - netapp
description: "Current Keystone performance and availability targets, minimum capacities and service credits."
---
# Keystone Service Levels

<div class="kb-summary">
Current Keystone performance and availability targets, minimum capacities and service credits.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

your_workload: "Your workload" {shape: rectangle}
service_level_target: "Service level target" {shape: rectangle}
usage_and_performance: "Usage and performance" {shape: rectangle}
agreement: "Agreement" {shape: rectangle}

your_workload -> service_level_target
service_level_target -> usage_and_performance
usage_and_performance -> agreement
```

!!! warning "Use your agreement"
    These are NetApp's targets for **Keystone STaaS**, checked in November 2026. They're
    **not guarantees**. Older subscriptions, including Keystone subscription services
    (version 1), may be different.

## Unified storage

Performance targets are for **each HA pair**:

| | Extreme | Premium | Standard | Value |
|---|---|---|---|---|
| Latency (90th percentile) | 1 ms or less | 1 ms or less | 4 ms or less | More than 4 ms |
| Maximum IOPS | 1M | 550K | 250K | NA |
| Maximum GBps | 40 | 20 | 10 | NA |
| Platform | AFF A-Series | AFF A-Series | AFF C-Series | FAS |
| Minimum committed capacity | 50 TiB | 50 TiB | 100 TiB | 100 TiB |

## Block-optimized storage

Performance targets are for **each HA pair**:

| | Extreme | Premium | Standard |
|---|---|---|---|
| Latency (90th percentile) | 1 ms or less | 1 ms or less | 4 ms or less |
| Maximum IOPS | 850K | 450K | 120K |
| Maximum GBps | 65 | 25 | 6 |
| Platform | ASA A-Series | ASA A-Series | ASA C-Series |
| Minimum committed capacity | 50 TiB | 50 TiB | 100 TiB |

You can add unified and block-optimized capacity in 25 TiB steps.

## Other storage

| Type | Service level | Minimum committed capacity | Added in steps of |
|---|---|---|---|
| AFX | Extreme | 200 TiB for each cluster | 100 TiB |
| Object (StorageGRID) | Standard | 200 TiB for each order | 25 TiB |
| Object (StorageGRID) | Value | 500 TiB for each order | 100 TiB |
| Cloud Volumes ONTAP | Cloud Volumes ONTAP | 4 TiB for each order | 1 TiB |

Each **AFX controller** has a latency target of 1 ms or less, and maximum targets of 625K
IOPS and 20 GBps.

For unified, block-optimized and AFX storage, the **IOPS and GBps targets are separate**.
NetApp measured them under set conditions, so your results may be different. Source:
[service levels](https://docs.netapp.com/us-en/keystone-staas/concepts/service-levels.html)

## Availability and performance goals

| Goal | Target |
|---|---|
| Availability | **99.999%** each month for each unified or block-optimized PSLI, or AFX controller |
| Performance | The latency target, based on samples that meet NetApp's rules. Unified **Value** isn't included |

**Guarantees aren't automatic.** NetApp offers them by nomination, so check whether your
agreement includes one. The availability goal doesn't count maintenance agreed with
NetApp, or problems outside its control. The performance goal also has rules on which
volumes count, and needs monitoring and AutoSupport to be on all the time.

| Availability below | Service credit |
|---|---|
| 99.999% | 5% |
| 99.99% | 10% |
| 99.9% | 25% |
| 99.0% | 50% |

For missed latency targets, the credit is 3% for each affected day. These percentages
apply only to the **affected share** of that service level's capacity fees, not your whole
bill.

To request a credit, open a **P3** case with the details NetApp asks for. Request it within
**six weeks** of NetApp confirming the problem. NetApp must approve it. Sources:
[availability](https://docs.netapp.com/us-en/keystone-staas/concepts/sla-availability.html),
[performance](https://docs.netapp.com/us-en/keystone-staas/concepts/sla-performance.html)

## Check your service levels

In NetApp Console, go to **Storage > Keystone > Subscriptions** and select a subscription
number. **Current consumption** shows the usage and capacity for each service level. Use
Digital Advisor to check performance.

## Burst Capacity

See [Usage Reporting](../usage-reporting/) for limits, rates and invoices.

## Changing Service Levels

You can move to a **higher** service level during the term, but not a lower one. Ask your
KSM about the cost, timing and data move. **Changing a QoS policy doesn't change your
subscription.** Source: [capacity rules](https://docs.netapp.com/us-en/keystone-staas/concepts/capacity-requirements.html)

## Common Issues

| Issue | What to do |
|---|---|
| Unexpected burst charges | Check **Accrued burst** in NetApp Console, then follow [Usage Reporting](../usage-reporting/) |
| High latency | Check the host, network and ONTAP. Don't change QoS just because of an old IOPS/TB figure |
| The service level doesn't match your order | Send your KSM the order and subscription number |

---

## See also

- [Keystone — Usage Reporting](../usage-reporting/)
- [Keystone — Lifecycle](../lifecycle/)
