---
tags:
  - netapp
description: "How Keystone works with dashboards, its API, ITSM tools and cloud storage."
---
# NetApp Keystone Integration

<div class="kb-summary">
How Keystone works with dashboards, its API, ITSM tools and cloud storage.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

keystone_api: "Keystone API" {shape: rectangle}
your_checks: "Your checks" {shape: rectangle}
itsm_or_reports: "ITSM or reports" {shape: rectangle}

keystone_api -> your_checks
your_checks -> itsm_or_reports
```

## Dashboards

Use **Storage > Keystone** in NetApp Console, or **General > Keystone Subscriptions** in
Digital Advisor. Source: [dashboard overview](https://docs.netapp.com/us-en/keystone-staas/integrations/dashboard-overview.html)

## Keystone API

The API can read your subscriptions and usage:

1. Create a **refresh token** in Digital Advisor. It expires after a week, or **once it's
   used**.
2. Exchange it for an access token. This also gives you a **new refresh token**, so save
   that in your password vault. The access token lasts one hour.
3. Send the access token in the `authorizationToken` header, **not** as a Bearer token.

Never put tokens in scripts, tickets or command history. Source:
[create tokens](https://docs.netapp.com/us-en/keystone-staas/rest-api/generate-tokens.html)

## ITSM Integration

You can copy usage from the API into ServiceNow or another tool, to update records or
charge teams for their usage.

- **Check for missing data:** treat a failed request, an empty list or missing usage as
  an error, **not as zero usage**
- **Alerts:** create alert monitors in NetApp Console. They can notify the users you
  choose. The guides used here don't describe the webhooks this page used to mention
- **Privacy:** check which names and account details you're copying, and who can see them

Source: [alert monitors](https://docs.netapp.com/us-en/keystone-staas/integrations/monitoring-alert-monitors.html)

## CloudOps Integration

A Keystone STaaS subscription can include Cloud Volumes ONTAP on AWS, Azure or Google
Cloud. Your cloud provider bills you separately for compute, storage and networking. An
AFX subscription can't include unified, block-optimized or object storage. Source:
[storage services](https://docs.netapp.com/us-en/keystone-staas/concepts/supported-storage-services.html)

---

## See also

- [Keystone — Scripts](../scripts/)
- [Keystone — Usage Reporting](../usage-reporting/)
