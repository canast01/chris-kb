---
tags:
  - dr
description: "Design disaster recovery: recovery time and data loss targets, the four strategies, network choices, dependencies, common mistakes and a design checklist."
---
# Disaster Recovery Design

<div class="kb-summary">
Decide how fast each service must be back, how much data it may lose, and what that costs. Everything else follows from those answers.
</div>

---

## Start with two numbers

- **Recovery time objective (RTO):** how long the service may be down.
- **Recovery point objective (RPO):** how much recent data you may lose, as time.

The **business** decides both, for each service, because it pays for them. IT says what each choice costs.

**Example of tiers.** Agree your own values:

| Tier | Example | RTO | RPO | Usual strategy |
|---|---|---|---|---|
| 1 | Orders, patient data | Minutes | Seconds to minutes | Warm standby or active-active |
| 2 | ERP, mail | A few hours | Up to 1 hour | Pilot light or warm standby |
| 3 | Intranet, reports | 1 day | 1 day | Backup and restore |
| 4 | Test, archive | Several days | 1 week | Backup and restore |

A service can't be better than what it depends on. If a tier 1 application needs a tier 3 database, the application is tier 3.

---

## Choose a strategy

```d2
direction: right

a: "Backup and restore\nrebuild, then restore"
b: "Pilot light\ndata live, servers off"
c: "Warm standby\nsmall copy is running"
d: "Active-active\nboth sites in use"

a -> b -> c -> d: "faster, more expensive"
```

| Strategy | Typical RPO | Typical RTO | Cost |
|---|---|---|---|
| Backup and restore | Hours | Up to a day | Low |
| Pilot light | Minutes | Tens of minutes | Medium |
| Warm standby | Seconds to minutes | Minutes | High |
| Active-active | Near zero | Near zero | Highest |

These figures are from AWS for cloud workloads. In your own data centers, measure them.

!!! danger "Replication isn't a backup"
    Replication also copies deleted files, corrupt data and encrypted data, often within seconds. Every strategy, even active-active, also needs backups from earlier points in time, with at least one copy that an administrator account can't change or delete.

**Synchronous or asynchronous?** Synchronous replication loses no confirmed data, but every write waits for the other site. That limits the distance. Asynchronous works over any distance, but the last changes are lost.

---

## Network

| Approach | Good | Bad |
|---|---|---|
| **Same addresses, network stretched over both sites** | Nothing to change in the applications | Network problems can reach both sites. Harder to run |
| **Same addresses, moved during failover** | No stretched network | The network must not be active at both sites. Moves whole networks only |
| **New addresses at the other site** | Simple network | DNS, firewall rules and fixed addresses in applications must change |

**DNS:** clients keep an old address until its time to live (TTL) ends. For names that move, use a short TTL such as 5 minutes **all the time**. A disaster doesn't announce itself, so lowering it only before a test hides the problem.

---

## Things that must work first

Applications come last. Check that these work at the other site **without** the main site:

1. Network, firewall, internet access and VPN
2. DNS, time, and Active Directory or another sign-in service
3. The password safe, certificates and license servers
4. Virtualization management and the backup server, **with its own configuration backup**
5. Storage, then databases, then applications, then load balancers

Also keep the runbook, contact list and emergency accounts somewhere you can reach when everything else is down.

---

## Decisions to write down

| Question | Think about |
|---|---|
| How much capacity is at the other site? | Enough for tiers 1 and 2 at normal load, not just enough to start them |
| How much bandwidth does replication need? | The peak rate of changes, plus the first full copy, plus catching up after an outage |
| Are the licenses valid there? | Ask each vendor in writing |
| How long can you run there? | Backups, monitoring and security must work there too |
| How do you go back? | Often harder than failover. Plan and test it |
| Who may declare a disaster? | At least two people, reachable day and night |

---

## Common mistakes

| Mistake | Better |
|---|---|
| The runbook was never tested | Test it on a [schedule](../recovery-testing/index.md) |
| All management tools are at the main site | Put a second set, or a way to rebuild them, at the other site |
| Databases and their logs are replicated separately | Put them in one consistency group |
| Nobody watches the replication delay | Alert well before it reaches the RPO |
| The backup system uses the same domain and passwords | Separate accounts, multifactor sign-in, and a copy that can't be changed |
| Ransomware isn't planned for | Failover doesn't help there. Plan an [isolated recovery environment](../ire/index.md) |
| Automatic failover without a third site | If the link between sites breaks, both may become active. Use a witness, or let people decide |

---

## Design checklist

- [ ] Every service has an owner, a tier, an RTO and an RPO, agreed by the business
- [ ] Dependencies are listed, and none has a weaker tier
- [ ] Replication delay is monitored
- [ ] Backups exist besides replication, one copy can't be changed, and one is at another place
- [ ] Capacity, licenses, firewall rules and certificates at the other site are checked
- [ ] Sign-in and DNS work there alone
- [ ] Failover **and** failback have a written runbook
- [ ] The last test is less than a year old, and its problems are solved

---

## Sources

- [AWS: disaster recovery options](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) and [recovery strategies](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel13-bp02.html)
- [NIST SP 800-34: contingency planning](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final)
- [CISA: StopRansomware guide](https://www.cisa.gov/stopransomware/ransomware-guide)

## See also

- [DR Runbooks](../runbooks/index.md)
- [Recovery Testing](../recovery-testing/index.md)
- [Service Level Objectives](../service-level-objectives/index.md)
