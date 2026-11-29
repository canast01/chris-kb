---
tags:
  - netapp
description: "How to contact NetApp about Keystone, and what to collect first."
---
# NetApp Keystone Vendor Support

<div class="kb-summary">
How to contact NetApp about Keystone, and what to collect first.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

check_the_impact: "Check the impact" {shape: rectangle}
collect_details: "Collect details" {shape: rectangle}
open_a_case: "Open a case" {shape: rectangle}
tell_your_ksm: "Tell your KSM" {shape: rectangle}

check_the_impact -> collect_details
collect_details -> open_a_case
open_a_case -> tell_your_ksm
```

## Keystone Success Manager

NetApp gives Keystone STaaS customers a dedicated **Keystone Success Manager** (KSM).
Contact them about billing, reports, capacity or renewals. Your agreement lists what else
they do. If a partner runs your service, ask who to contact first. For Keystone XaaS,
**contact your partner**.

## Support Portal

Sign in to the [NetApp Support Site](https://mysupport.netapp.com) to open a case. If you
don't have an account, register with the serial number of one of the nodes in your
subscription.

| Region | Phone |
|---|---|
| US and Canada | 888 463 8277 |
| Europe | 00 800 44 638277 |
| India | 000 800 100 8948 |

NetApp's guide also links to more numbers. Source:
[Keystone support](https://docs.netapp.com/us-en/keystone-staas/concepts/support-services.html)

## Opening a Case

1. If production is down or data is at risk, **call now**. Don't wait to collect everything.
2. Give the subscription number, affected systems, impact and start time.
3. Say whether it's about storage, performance, the Collector, usage or billing.
4. Record the case number, then tell your KSM or partner.

For service credits, open a **P3** case and follow the
[service credit rules](../service-levels/).

## Information to Collect

- The dashboard, usage report and invoice for the **same dates**
- The Collector version, health result and relevant logs
- For storage problems, the affected volumes, controllers and events
- Any recent changes

To create a support bundle, run `keystone-collector-tui` and choose **Troubleshooting >
Generate Support Bundle**. This doesn't work if the Collector's home directory uses
**NFSv4 with Kerberos**.

Bundles and logs can include private details. **Check your company's rules first**, and
send files only through your NetApp case. Never send passwords or tokens. Sources:
[health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html), [known limitations](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-limitations.html)

## Response times

These depend on your agreement. The old response times and promise of free hardware
repairs were removed because the guides used here don't support them. NetApp's
availability target is **99.999%**, not 99.9999%, and
[guarantees aren't automatic](../service-levels/).

## Escalation

Ask NetApp Support to escalate the case, then give your KSM or partner the case number,
impact and deadline. If that doesn't work, use the contacts in your agreement.

---

## See also

- [Keystone — Troubleshooting](../troubleshooting/)
- [Keystone — Service Levels](../service-levels/)
