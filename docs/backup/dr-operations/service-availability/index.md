---
tags:
  - dr
description: "Measure service availability: how to calculate it, what each percentage allows, how to check from outside, and how to report downtime."
---
# Service Availability

<div class="kb-summary">
Availability is the share of time, or of requests, in which the service works **for users**. A server can be up while the service is down, so measure from the user's side.
</div>

---

## Calculate it

**By time:** availability = (total time − downtime) ÷ total time

**By requests:** availability = good requests ÷ all valid requests. This is fairer for busy services, because a failure at night touches fewer users.

| Target | Allowed downtime in 30 days | In a year |
|---|---|---|
| 99% | 7 h 12 min | 3 days 15 h 36 min |
| 99.5% | 3 h 36 min | 1 day 19 h 48 min |
| 99.9% | 43 min 12 s | 8 h 46 min |
| 99.95% | 21 min 36 s | 4 h 23 min |
| 99.99% | 4 min 19 s | 53 min |

**Parts in a row multiply.** If a service needs a network, a server and a database with 99.9% each, it can reach about 99.7% only.

Decide beforehand whether planned maintenance counts. Users notice it either way.

---

## Measure it

```d2
direction: right

p: "Checks from\nseveral places"
s: "The service\n/health page" {shape: rectangle}
d: "Its database and\nother dependencies" {shape: cylinder}
a: "Alert only if\nseveral checks fail"
r: "Record start\nand end"

p -> s: "every 30 to 60 s"
s -> d: "short test"
p -> a -> r
```

- Check from **outside** your own network too.
- Test something real, such as a sign-in or a search, not only that a port is open.
- Alert after several failures in a row, so one lost packet doesn't wake anyone.
- The monitoring itself must run somewhere else. If it's down with the service, nobody hears about it.

---

## Example: Amazon Route 53 health check

Route 53 checks a public address from several regions. It costs a small amount each month.

```bash
# Create an HTTPS check every 30 seconds. Three failures in a row mean unhealthy
aws route53 create-health-check \
  --caller-reference "$(date +%s)" \
  --health-check-config '{
    "Type": "HTTPS",
    "FullyQualifiedDomainName": "<app-host>",
    "Port": 443,
    "ResourcePath": "/health",
    "EnableSNI": true,
    "RequestInterval": 30,
    "FailureThreshold": 3
  }'

# What do the checkers see?
aws route53 get-health-check-status --health-check-id <id> \
  --query 'HealthCheckObservations[*].{Region:Region,Status:StatusReport.Status}' --output table
```

It checks from the internet, so your firewall must allow the Route 53 checkers. It doesn't check whether the TLS certificate is valid, so monitor that separately.

---

## Record each outage

```text
Service:
Users affected (all, some, which):
Started:            Noticed:            Fixed:
Downtime:           Share of this month's allowance:
How it was noticed (monitoring or users?):
Cause:
Link to the incident review:
```

If users notice outages before your monitoring does, improve the monitoring first.

---

## Report it

| Report | For | Contents |
|---|---|---|
| Live dashboard | Operations | What's down now |
| Each month | Service owners, management | Target, result, each outage in one line |
| Each quarter | Management | Trend, repeated causes, what's needed |

---

## Sources

- [Amazon Route 53: how health checks work](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover-determining-health-of-endpoints.html)
- [Google SRE: service level objectives](https://sre.google/sre-book/service-level-objectives/)

## See also

- [Service Level Objectives](../service-level-objectives/index.md)
- [Reliability Engineering](../reliability-engineering/index.md)
