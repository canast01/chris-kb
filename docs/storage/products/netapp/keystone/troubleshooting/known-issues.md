---
tags:
  - troubleshooting
  - keystone
  - netapp
  - known-issues
description: "Keystone limitations and known issues listed by NetApp."
---
# NetApp Keystone — Known Issues and Error Codes

<div class="kb-summary">
Keystone limitations and known issues listed by NetApp.

*Applies to: NetApp Keystone STaaS*
</div>
![NetApp Keystone — Known Issues and Error Codes](../../../../../assets/storage-netapp-keystone-troubleshooting-known-issues.svg)

```d2
direction: down

check_netapp_guides: "Check NetApp guides" {shape: rectangle}
compare_the_symptoms: "Compare the symptoms" {shape: rectangle}
collect_details: "Collect details" {shape: rectangle}
open_a_case: "Open a case" {shape: rectangle}

check_netapp_guides -> compare_the_symptoms
compare_the_symptoms -> collect_details
collect_details -> open_a_case
```

## Before you begin

- These issues come from NetApp's guides, **checked in November 2026**. Check the latest
  versions before you change anything
- The old waits of 24 to 48 hours had no source. **If usage is missing, don't just wait:**
  check the Collector
- For storage issues, see [ONTAP Known Issues](../../../ontap/troubleshooting/known-issues/)

## Keystone Collector

| Problem | Cause or limitation | What to do |
|---|---|---|
| StorageGRID usage isn't collected, and the log includes `AuthResponse.data` | StorageGRID SSO is on, which the Collector doesn't support | Ask NetApp. **Don't turn off SSO without security approval** |
| The VM won't start and says `Property 'Gateway' must be configured` | vSphere 8.0 Update 1 | Follow the NetApp article linked below |
| It can't reach devices in 10.88.0.0/16 | This happens while `ks-collector` is running | Follow the NetApp article linked below |
| Certificate errors when the firewall inspects TLS | The Collector doesn't trust your root CA | Add your approved [root CA](https://docs.netapp.com/us-en/keystone-staas/installation/configuration.html). **Keep certificate checks on** |
| A support bundle can't be created | Its home directory uses NFSv4 with Kerberos | Follow the NetApp article linked below |
| `fapolicyd` problems on RHEL 8.x with DISA STIG settings | An occasional problem listed by NetApp | NetApp suggests permissive mode, which **makes the server less secure**. Get security approval first |

Articles and sources: [known limitations](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-limitations.html),
[Collector health](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Dashboard and billing

NetApp doesn't list a workaround for any of these:

| Problem | What to do |
|---|---|
| AutoSupport subscriptions can get **incorrect invoices** | Compare them with your usage, and contact your KSM |
| Committed capacity can't be changed in NetApp Console | Contact your KSM |
| The forecast shows a false drop | Use actual usage as well |
| Expired subscriptions show yesterday's date as the end date | Check your agreement |
| **QoS Policy Type** shows `QoS` when there's no policy | Check the policy in ONTAP |
| Volume Summary shows zero for primary and linked subscriptions | **Don't treat this as zero usage.** Check the subscription's usage instead |

Source: [known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html)

---

## See also

- [NetApp ONTAP — Known Issues](../../ontap/troubleshooting/known-issues.md)
- [Keystone — Troubleshooting](index.md)
