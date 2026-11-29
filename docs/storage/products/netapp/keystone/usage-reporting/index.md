---
tags:
  - netapp
description: "How to check Keystone usage, burst charges, invoices and Collector health."
---
# Keystone Usage Reporting

<div class="kb-summary">
How to check Keystone usage, burst charges, invoices and Collector health.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

check_the_collector: "Check the Collector" {shape: rectangle}
review_usage: "Review usage" {shape: rectangle}
compare_the_invoice: "Compare the invoice" {shape: rectangle}
ask_your_ksm: "Ask your KSM" {shape: rectangle}

check_the_collector -> review_usage
review_usage -> compare_the_invoice
compare_the_invoice -> ask_your_ksm
```

## Check usage

1. In NetApp Console, go to **Storage > Keystone > Subscriptions**.
2. Select a subscription number to open **Current consumption**.
3. Open **Consumption trend**, then choose **Historical consumption** for usage or
   **Accrued burst** for burst charges.

In Digital Advisor, go to **General > Keystone Subscriptions**. These steps replace the
old BlueXP Digital Wallet steps. Sources:
[current usage](https://docs.netapp.com/us-en/keystone-staas/integrations/current-usage-tab.html),
[usage trends](https://docs.netapp.com/us-en/keystone-staas/integrations/consumption-tab.html)

## Keystone Collector

Run these **on the Collector**. They don't change anything:

```bash
# On the Collector
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:7777/uber/health
sudo journalctl -u ks-collector --since "1 hour ago"
sudo journalctl -u ks-health --since "1 hour ago"
sudo journalctl -u ks-autoupdate --since "1 day ago"
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html
```

| Result | Meaning |
|---|---|
| `200` | Every monitored part is healthy |
| `503` | At least one part isn't healthy. Check `component_details` |
| `403` | The computer isn't on the allow list. **This says nothing about the Collector's health** |
| No reply | The check failed. Don't treat this as healthy |

Even `200` doesn't prove that the latest usage was uploaded. Check the `ks-collector` log
for an upload that returned `201 Created`, and check the dates on the dashboard. If
uploads have stopped, tell NetApp. Don't assume missing usage is zero, or that old data
will be sent later. If your site uses AutoSupport or private mode, follow NetApp's steps
for that instead.

## How burst is billed

- **How it's measured:** burst depends on how much you go over your committed capacity
  **and for how long**. It isn't based on your highest usage that month
- **Limit:** it's 20% above committed capacity by default. Unified and block-optimized
  storage have 40% and 60% options. NetApp flags usage above the limit, but the guides
  used here **don't say it's blocked**
- **First 60 days:** NetApp doesn't charge for burst for 60 days from the start date
- **Rate:** NetApp says burst costs the **same** as committed capacity for that storage
  type and service level. Its formula also lists a separate burst rate. **Check your
  agreement and get your rate in writing**

| Billing | When you're invoiced |
|---|---|
| Monthly | The following month, including any burst |
| Quarterly, every six months or yearly | Committed capacity at the start of the period, and burst at the end of each quarter |

Sources: [pricing](https://docs.netapp.com/us-en/keystone-staas/concepts/pricing.html),
[burst](https://docs.netapp.com/us-en/keystone-staas/concepts/burst-capacity.html)

### What counts as usage

| Item | How it's billed |
|---|---|
| Clones | Like normal volumes |
| SnapMirror destinations | At the destination's service level |
| LUNs | At the service level of the volume they're in |
| Temporary volumes, and system or SVM root volumes | Not billed |

Used capacity includes snapshots. Don't delete clones, replicas or snapshots just to cut
costs. Find out who needs them first. Sources:
[volume billing](https://docs.netapp.com/us-en/keystone-staas/concepts/misc-volume-billing.html),
[usage trends](https://docs.netapp.com/us-en/keystone-staas/integrations/consumption-tab.html)

## Find large volumes

```bash
# On the ONTAP cluster
volume show -fields size,used,percent-used,size-used-by-snapshots
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-show.html
```

ONTAP's command line doesn't have Linux tools such as `sort` and `grep`. Copy the output
to another tool to sort it. **This output isn't your Keystone bill**: subscriptions can be
billed on logical, physical or provisioned capacity. Check **Usage type** in NetApp
Console.

## Reporting Discrepancies

1. Save the invoice and a usage report for the **same subscription and dates**.
2. Check your billing period, usage type, committed capacity and burst rate.
3. Check for gaps in the usage data, and for new volumes, clones or replicas.
4. Contact your KSM or open a case as soon as possible. Check your agreement for the
   deadline to dispute an invoice.

NetApp's [known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html) include **incorrect invoices
for AutoSupport subscriptions**. They also include wrong expiry dates for expired
subscriptions and a false drop in usage forecasts. No workarounds are listed.

## Key Metrics

| Metric | Where to check | What to look for |
|---|---|---|
| Committed capacity | Current consumption | It matches your agreement |
| Accrued burst | Consumption trend | It matches your invoice |
| Usage above the burst limit | Historical consumption | Any use. Tell your KSM |
| Collector health | On the Collector | `200` and recent successful uploads |

---

## See also

- [Keystone — Service Levels](../service-levels/)
- [Keystone — Health Checks](../operations/health-checks/)
