---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
---
# Dell AIOps — Troubleshooting

```d2
direction: right

common_problems: "Common problems" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}

common_problems -> verify_resolution
```

## Before you begin

- **Access:** a Dell AIOps account with the Admin or Standard role; the Admin role to see the Audit Log
- **Gather first:** the system name, the alert or health issue text, timestamps and what changed recently
- **Scope:** one system, a site, or every system
- **Escalation:** open a Dell support ticket before any risky step on the system itself

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). The API calls that were here
(listing "AI alerts" by confidence, dismissing them as false positives for model feedback) aren't in Dell's
documents and the API is read-only, so they were removed.

---

## Common problems

| Symptom | Likely cause | What to do |
|---|---|---|
| System missing from **Monitor > Infrastructure** | Connectivity not set up, or secure connect gateway problem | Check connectivity in the system's own tool and on the **Connectivity** page |
| Health score in gray | Connectivity problem; score is uncertain | Check the system's connectivity |
| Blue dash instead of a score | System added recently | Wait for its first data |
| VMware, Connectrix or PowerSwitch data missing | Collector down or out of date | Check the **Collectors** section; update it from **Manage > System Updates > Collector** |
| Alert won't clear | Alerts clear only on the system | Clear it on the system, then wait for the next upload |
| No alert emails | Not subscribed, digest mode, emails-per-day limit or filters | The user checks **Admin > Settings > Notifications** and **Sites and Systems** |
| Webhook not received | Wrong payload URL, the receiver rejects it, or a failed signature check | Run **Test Webhook**, check the delivery status, then **Redeliver** |
| API returns 401 | Token expired (one hour) or credentials expired (one year) | Request a new token; replace expired credentials on the Integrations page |
| User can't see a system | Site access or Sites and Systems filter | Check the user's site access and filters |

## Verify resolution

- The symptom no longer occurs
- The system shows a current health score under **Monitor > Infrastructure**
- Record what you changed in the ticket

---

## See also

- [Alerts](../alerts/)
- [Architecture](../architecture/)
- [Cli Reference](../cli-reference/)
- [Deploy](../deploy/)
- [Design Standards](../design-standards/)
- [Insights](../insights/)
- [Integration](../integration/)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Operations](../operations/)
- [Recommendations](../recommendations/)
- [Reporting](../reporting/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Vendor Support](../vendor-support/)
- [Dell AIOps — Overview](../)
