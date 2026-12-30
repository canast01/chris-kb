---
tags:
  - san
  - operations
description: "Anomaly levels in Nexus Dashboard, when to acknowledge or suppress them, SAN alarm policies, and how to test that alerts arrive."
---
# Cisco Nexus Dashboard — Alerts

<div class="kb-summary">
What the alerts mean, how to handle them, and how to be sure that they arrive.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "New anomaly"
q1: "Is it a real problem?" {shape: diamond}
fix: "Fix it"
q2: "Could it matter one day?" {shape: diamond}
ack: "Acknowledge it"
sup: "Suppress it"
a -> q1
q1 -> fix: "Yes"
q1 -> q2: "No"
q2 -> ack: "Yes, or not sure"
q2 -> sup: "Never"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** an Observer can look. You need more rights to change rules
- **Changes:** **a wrong rule can hide a real fault**
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## The Four Levels

| Level | Meaning | What to do |
|---|---|---|
| **Critical** | Something is down, such as a switch or fabric | Act now |
| **Major** | A connection could be at risk | Look at it today |
| **Minor** | No direct effect yet, such as a few interface errors | Look at it this week |
| **Warning** | Not best practice, such as only one power supply | Plan it |

The meanings are Cisco's. The times are our suggestion.

## Acknowledge or Suppress

| | Acknowledge | Suppress |
|---|---|---|
| Hides it from the normal list | Yes | Yes |
| You can find it again | Yes, choose **Acknowledged** | No |
| It comes back if you delete the rule | Yes | **No** |

!!! danger "Be very careful with Suppress"
    Nexus Dashboard doesn't show a suppressed anomaly again, **even after you delete the rule**. If a rule covers **All Fabrics**, *Suppress* is the only choice you get. Use one fabric at a time, and choose **Acknowledge** if you aren't sure.

Rules can also change the level, or add a comment such as a ticket number. See [Detecting anomalies](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/detecting-anomalies.html).

## SAN Alarms

SAN fabrics also have alarm policies:

| Policy | Watches |
|---|---|
| Device health | Switch can't be reached by SNMP or SSH, temperature, processor, memory |
| Interface health | Port up or down, errors, discards, bandwidth |
| Syslog | Messages that you choose |
| SAN Insights | Slow storage conversations. **Off by default** |
| `pm_optics_predict` | Optical modules outside their limits. You can't change this one |

More: [Event analytics for SAN](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/event-analytics-san.html).

## Send Alerts

See [Integrations](../architecture/integrations.md#where-alerts-and-logs-can-go).

**Test it every month.** Cause a harmless alert, such as turning off an unused port on a test switch, and check that it arrives. No alerts can mean that all is well, or that sending is broken.

## When an Alert Doesn't Arrive

1. Is the anomaly in the web interface? If not, look at the rules above
2. Can the nodes reach the mail or syslog server? Check the firewall
3. Did the server refuse it? Look in **its** logs
4. For traps: does the switch send to port **2162**? Check with `show snmp host`

## Verify

- A test alert arrived this month
- You know the reason for every suppress rule
- No critical anomaly is older than one day

## See also

- [Health Checks](health-checks.md)
- [Fabric Health](fabric-health.md)
- [Integrations](../architecture/integrations.md)
