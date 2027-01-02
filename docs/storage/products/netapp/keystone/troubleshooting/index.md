---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "Where to start with Keystone Collector, usage, performance and billing problems."
---
# NetApp Keystone Troubleshooting

<div class="kb-summary">
Where to start with Keystone Collector, usage, performance and billing problems.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

check_the_impact: "Check the impact" {shape: rectangle}
run_read_only_checks: "Run read-only checks" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
call_netapp_if_needed: "Call NetApp if needed" {shape: rectangle}

check_the_impact -> run_read_only_checks
run_read_only_checks -> find_the_cause
find_the_cause -> call_netapp_if_needed
```

## Before you begin

- If production is down or data is at risk, **call NetApp now**. See
  [Vendor Support](../vendor-support/)
- Note when the problem started, what's affected and any recent changes
- **Don't delete data, run a resync, change QoS or turn off certificate checks** to test an
  idea
- These checks follow NetApp's guides, but **weren't run on a real Keystone system**

---

## Common Issues

| Problem | What to do |
|---|---|
| The Collector isn't sending usage | Run the checks below, then follow [Common Issues](../operations/common-issues/) |
| Burst charges are too high | Follow [Usage Reporting](../usage-reporting/). Don't delete data to reduce the bill |
| Performance is low | Check the host, network and ONTAP, then compare the results with the [targets](../service-levels/) |
| You're running out of committed capacity | Contact your KSM. Check ONTAP's actual free space separately |
| Dashboard data is old | Check the Collector's health and upload logs |
| The invoice looks wrong | Compare it with usage for the same dates, and check the [known issues](known-issues/) |
| A volume seems to be in the wrong service level | Ask your KSM. **Don't change its QoS policy yourself** to try to fix billing |

## Diagnostic

```bash
# On the Collector
curl -sS -w '\nHTTP %{http_code}\n' http://127.0.0.1:7777/uber/health
sudo journalctl -u ks-collector --since "1 hour ago"
sudo journalctl -u ks-health --since "1 hour ago"
sudo journalctl -u ks-autoupdate --since "1 day ago"
```

Official help: [NetApp Keystone, monitor health](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html).

| Result | Meaning |
|---|---|
| `200` | Every monitored part is healthy |
| `503` | At least one part isn't healthy. Check `component_details` |
| `403` | The computer isn't on the allow list. **This says nothing about the Collector's health** |
| No reply | The check failed. Don't treat this as healthy |

For storage problems, run these on the **ONTAP cluster**:

```bash
volume show -fields size,used,percent-used,size-used-by-snapshots
event log show -severity EMERGENCY -time >24h
event log show -severity ALERT -time >24h
event log show -severity ERROR -time >24h
```

Official help: [NetApp, event log show](https://docs.netapp.com/us-en/ontap-cli/event-log-show.html).

Run all three event checks. `ERROR` alone doesn't include the more serious levels.

## Log Locations

- **Collector:** use `journalctl` for `ks-collector`, `ks-health` and `ks-autoupdate`. The
  old log folder isn't in the NetApp guides used here
- **ONTAP:** use the event commands above
- **Usage and billing:** use NetApp Console or Digital Advisor

Source: [health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

## Before Calling Support

Use the [support checklist](../vendor-support/). Remove passwords and tokens from anything
you send.

## Verify resolution

- The original problem has stopped
- The Collector returns `200`, and new uploads returned `201 Created`
- Usage is up to date for every expected subscription, and you've told NetApp about any gaps

---

## See also

- [Architecture](../architecture/)
- [Cli Reference](../operations/cli-reference.md)
- [Design Standards](../architecture/design-standards.md)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Operations](../operations/)
- [Scripts](../operations/scripts.md)
- [Security](../security/)
- [Service Levels](../service-levels/)
- [Usage Reporting](../usage-reporting/)
- [Vendor Support](../vendor-support/)
- [NetApp Keystone — Overview](../)
