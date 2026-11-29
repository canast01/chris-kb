---
tags:
  - netapp
  - operations
description: "Read-only checks for the Keystone Collector, usage, burst and alerts."
---
# Keystone — Health Checks

<div class="kb-summary">
Read-only checks for the Keystone Collector, usage, burst and alerts.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

collector_health: "Collector health" {shape: rectangle}
upload_logs: "Upload logs" {shape: rectangle}
dashboard_usage: "Dashboard usage" {shape: rectangle}
alerts_and_cases: "Alerts and cases" {shape: rectangle}

collector_health -> upload_logs
upload_logs -> dashboard_usage
dashboard_usage -> alerts_and_cases
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Run This Routine

1. Check the Collector's health and logs using the commands below.
2. Look for a recent upload that returned `201 Created`.
3. In NetApp Console, check that usage is up to date for **every subscription you expect**.
4. Compare usage with your committed capacity and burst limit.
5. Review alerts, performance and open cases.

A missing subscription, missing usage or a failed check is **UNKNOWN, not healthy**. Use
your own limits for how old usage can be. NetApp's guides used here don't give one.

## Collector Health Commands

Run these on the Collector:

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

The old `keystone-collector` service name isn't in NetApp's list of log services. Source:
[health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Health Check Criteria

- [ ] The Collector returns `200`, and recent uploads returned `201 Created`
- [ ] Every expected subscription and service level is listed with up-to-date usage
- [ ] Usage above committed capacity is expected, and **nothing is above the burst limit**
- [ ] Alert monitors cover every subscription and notify the right people
- [ ] Performance is checked against [NetApp's rules](../../service-levels/)
- [ ] Open cases and [known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html) have been reviewed

A missing QoS policy **doesn't prove that a volume is billed incorrectly**. Don't change
QoS policies because of the old checks.

## ONTAP capacity

```bash
# On the ONTAP cluster
volume show -fields size,used,percent-used,size-used-by-snapshots
storage aggregate show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-show.html
```

Use these to find large volumes and low free space. **They don't calculate your bill.**

## Weekly review

| Check | What to do |
|---|---|
| Usage is growing | Check **Consumption trend**. The forecast may show a **false drop**, so don't rely on it alone |
| Burst is increasing | Find the cause, then ask your KSM about your options |
| The invoice looks wrong | Save the report for the same dates, then contact your KSM |
| The subscription ends soon | Check the end date and auto-renewal status |

For automated checks, see [Scripts](../../scripts/). Sources:
[usage trends](https://docs.netapp.com/us-en/keystone-staas/integrations/consumption-tab.html),
[known issues](https://docs.netapp.com/us-en/keystone-staas/release-notes/known-issues.html)

## Verify

- The Collector returns `200`, and its log shows successful uploads
- The dashboard shows usage dated after the change
- Subscriptions, service levels and committed capacity match your agreement

---

## See also

- [Keystone — Procedures](../procedures/)
- [Keystone — CLI Reference](../cli-reference/)
