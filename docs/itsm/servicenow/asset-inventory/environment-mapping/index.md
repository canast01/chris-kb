---
tags:
  - servicenow
  - cmdb
description: "Environment mapping: find dependencies with ss and firewall logs, record them for each application, a filled-in example, and keep the map up to date."
---
# Inventory — Environment Mapping

<div class="kb-summary">
What does this application need, and who needs it? A map that helps at night, before changes and before a move.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

w: "Web shop"
m: "Mobile app"
p: "Payments API\npay-api-01 to 03"
d: "Database\npay-db"
f: "Fraud check"
v: "Vault"
s: "Mail relay"

w -> p: "HTTPS 443"
m -> p: "HTTPS 443"
p -> d: "5432"
p -> f: "HTTPS 443"
p -> v: "8200"
p -> s: "SMTP 25"
```

## Find dependencies

Ask the team first, then look. People forget the job that only runs at the end of the month.

```bash
sudo ss -tlnp                                   # what does this server offer?
sudo ss -Htnp state established                 # who's connected right now?
```

One look isn't enough. Collect for a few weeks:

```bash
# Every 5 minutes by cron, as root. Remote address and port of outgoing connections
ss -Htn state established | awk '{print $4}' >> /var/log/connections.txt
```

```bash
sort /var/log/connections.txt | uniq -c | sort -rn | head -40
```

Also useful: firewall logs, VPC flow logs, configuration files (search for `host`, `url`, `server`), and DNS queries.

## For each application, one page

An invented example:

```text
APPLICATION       Payments API                 Importance: business critical
Does              Takes payments from shop and app
Technical owner   <name>        Business owner   <name>        On-call   group Payments
Runs on           pay-api-01, -02, -03 behind the load balancer pay-lb
Address           api.payments.example.com, certificate renews by itself

WHO NEEDS IT
Web shop          HTTPS 443     without it: no payment possible
Mobile app        HTTPS 443     same
Billing job       HTTPS 443     daily at 2:00, can catch up for 3 days
```

| Needs | Port | If it's missing |
|---|---|---|
| Database `pay-db` | 5432 | Everything stops |
| Vault | 8200 | Runs until the next restart, then nothing |
| Fraud check | 443 | Payments wait |
| Mail relay | 25 | Only confirmations are missing |
| DNS, time, sign-in | 53, 123, 636 | Everything, after a while |

The last column is the most valuable one. It tells you at night what can wait.

**No passwords here**, and don't publish it: such a map is exactly what an attacker is looking for.

## In ServiceNow

- Applications and servers as CIs, connected with relationships: [CMDB](../cmdb/index.md).
- *Service Mapping* draws the map automatically from the entry address of an application.
- In the CI: icon for the **dependency view** shows the map.

## Start order

From the map you get the order after a power failure:

1. Network, DNS, time
2. Storage
3. Virtualization
4. Sign-in (directory)
5. Vault, databases
6. Applications
7. Web servers, load balancer

Look for **circles**: does the vault need the directory, whose server runs on a cluster whose password is in the vault? Then you need an emergency access that works without all of it.

## Keep it up to date

- With each change that adds a connection
- Once a year with the team, 30 minutes for each important application
- After each incident: was the map right?

## Sources

- [ss](https://man7.org/linux/man-pages/man8/ss.8.html)

## See also

- [Business Impact Assessment](../../incident-management/impact/index.md)
- [Migration Procedure](../../lifecycle/migration-procedure/index.md)
