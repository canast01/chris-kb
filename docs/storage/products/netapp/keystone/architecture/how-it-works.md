---
tags:
  - architecture
  - netapp
description: "How Keystone is run, how usage is collected and how billing works."
---
# Keystone — How It Works

<div class="kb-summary">
How Keystone is run, how usage is collected and how billing works.

*Applies to: Keystone STaaS*
</div>
![Keystone — How It Works](../../../../../assets/storage-netapp-keystone-architecture-how-it-works.svg)

## Overview

NetApp Keystone STaaS is a storage subscription. You choose the type of storage and its
**performance service levels** (PSLs), then pay for the capacity you commit to and any
extra usage, called **burst**. It's available for:

- **Your site:** unified, block-optimized, AFX and object storage
- **The cloud:** Cloud Volumes ONTAP. You buy its compute, storage and network services
  from your cloud provider

```d2
direction: down

storage_systems: "Storage systems" {shape: rectangle}
usage_collection: "Usage collection" {shape: rectangle}
netapp_billing: "NetApp billing" {shape: rectangle}
dashboard_and_invoices: "Dashboard and invoices" {shape: rectangle}

storage_systems -> usage_collection
usage_collection -> netapp_billing
netapp_billing -> dashboard_and_invoices
```

## Who runs it

| Model | Who to ask |
|---|---|
| **Customer-operated** | Your own teams run the storage. Your contract says which requests go to NetApp |
| **Partner-operated** | A service provider or reseller is involved. Ask them which tasks they handle |
| **Keystone XaaS** | A separate offering from NetApp partners. Ask your partner |

Don't assume who patches, upgrades or monitors a system. Check your agreement. Source:
[operational models](https://docs.netapp.com/us-en/keystone-staas/concepts/operational-models.html)

## Service levels

NetApp sets targets for each **performance service level instance** (PSLI). For unified
and block-optimized storage, that's one HA pair. For AFX, it's one controller. These are
targets, not guarantees. See [Service Levels](../../service-levels/).

## Billing

- **Committed capacity** is billed in full, even if you use less
- **Burst** depends on **how much** you go over and **for how long**, not your highest
  usage that month. NetApp records usage at least every five minutes
- **The burst limit** is 20% above your committed capacity by default. Unified and
  block-optimized storage have 40% and 60% options

See [Usage Reporting](../../usage-reporting/) for rates and invoices, and
[Lifecycle](../../lifecycle/) for capacity changes.

## How usage is collected

**Keystone Collector** is the standard way to collect usage. For ONTAP, there are three
options:

| Option | What it needs |
|---|---|
| [Directly from ONTAP](https://docs.netapp.com/us-en/keystone-staas/installation/addl-req.html) | ONTAP 9.8 or later, and an account with the `readonly` role and `http` access |
| [Through Unified Manager](https://docs.netapp.com/us-en/keystone-staas/installation/addl-req.html) | Unified Manager **later than 9.10 and earlier than 9.16P2**, an Operator account and API Gateway turned on |
| [AutoSupport](https://docs.netapp.com/us-en/keystone-staas/installation/asup-config.html) | Approval from Keystone support. The Collector isn't used |

NetApp's [port list](https://docs.netapp.com/us-en/keystone-staas/installation/vapp-prereqs.html) only covers Unified Manager and
says it's required for ONTAP, so **it doesn't include the direct connection**. Find out
which option your site uses. **Don't remove a firewall rule until NetApp confirms
it isn't needed.** For StorageGRID, the Collector connects to the admin nodes on TCP 443.
See [Ports](../ports/) and [Install & Upgrade](../../operations/install-upgrade/).

### Private mode

Sites with limited or no internet access can use **private mode**. The Collector saves
usage files locally, and you check them and send them to NetApp. Some files are **plain
text**, so limit who can open them. Source:
[Keystone in private mode](https://docs.netapp.com/us-en/keystone-staas/dark-sites/overview.html)

## Dashboards

| Task | NetApp Console | Digital Advisor |
|---|---|---|
| View subscriptions and usage | Yes | Yes |
| View the timeline, alerts and alert monitors | Yes | No |
| View performance | No | Yes |

NetApp Console replaces the old BlueXP steps on these pages. Source:
[dashboard overview](https://docs.netapp.com/us-en/keystone-staas/integrations/dashboard-overview.html)

## Hardware changes

NetApp chooses the hardware, and can replace or refresh it when it decides that's
appropriate. The guides used here **don't give a schedule**, and don't promise that
there'll be no downtime or price change. Check your agreement, then agree on the
maintenance window, data protection and rollback plan. Source:
[Keystone infrastructure](https://docs.netapp.com/us-en/keystone-staas/concepts/infra.html)

---

## See also

- [Keystone — Design Standards](../design-standards/)
- [Keystone — Integrations](../integrations/)
