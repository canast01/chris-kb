---
tags:
  - architecture
  - netapp
description: "See Keystone usage in NetApp Console and Digital Advisor, read it with the API, and send it to ServiceNow or another tool."
---
# NetApp Keystone — Integrations

<div class="kb-summary">
See your usage, and send it to other tools.

*Applies to: NetApp Keystone STaaS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
k: "Keystone"
c: "People: NetApp Console,\nDigital Advisor"
a: "API"
q: "Data complete?" {shape: diamond}
i: "ServiceNow\nor a report"
e: "Error.\nNot zero usage"
k -> c
k -> a -> q
q -> i: "yes"
q -> e: "no"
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

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Scripts](../operations/scripts.md)
