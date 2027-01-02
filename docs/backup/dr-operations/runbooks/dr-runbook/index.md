---
tags:
  - dr
description: "A template for a disaster recovery: who decides, whom to call, five phases with checks, and the way back. Names and times are examples."
---
# Disaster Recovery Runbook

<div class="kb-summary">
A template for a disaster, from the decision to the way back. Put in your own names and times, print it, and **test it**.

*Applies to: any company with a second site or backups*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "0. Decide, and\nget the team"
b: "1. Is the old site off?\nIs the copy clean?"
c: "2. Network, sign-in,\nmanagement"
e: "3. Storage and data"
f: "4. Servers and apps"
g: "5. Work from there,\nplan the way back"
a -> b -> c -> e -> f -> g
```
!!! danger "Two rules before you switch anything"
    1. **The old site must be off or cut off.** Losing contact **doesn't prove** that. If both sites write, you lose data
    2. **Ransomware?** Security checks **both** copies first. Switching can spread the attack. Use the [isolated environment](../../ire/index.md)

**When to use this:** a whole site or many systems are gone. One broken server is a normal incident.

## Before you begin

Fill this in **today**, not in the emergency. Keep a copy on paper, outside the company.

| Role | Name and phone | Deputy |
|---|---|---|
| Leads, and decides | ___ | ___ |
| Network | ___ | ___ |
| Storage and backup | ___ | ___ |
| Servers and VMware | ___ | ___ |
| Security | ___ | ___ |
| Talks to staff and customers | ___ | ___ |

- [ ] A way to talk **without** your own network, e-mail and sign-in
- [ ] Passwords for the emergency, in a real safe
- [ ] Support numbers and contract numbers of the vendors
- [ ] The order in which systems must start
- [ ] For each system: how long may it be down (RTO), how much data may be lost (RPO)? See [DR Design](../../dr-design/index.md)

## 0. Decide

| What happened | Who decides |
|---|---|
| Site is gone: fire, water, long power failure | head of IT, or the deputy |
| Site is cut off, with no end in sight | head of IT, or the deputy |
| One service can't be repaired | its owner, with IT |
| Attack | security **and** head of IT, together |

1. Write down the time and the decision
2. Call the team. One person leads, one writes everything down
3. Tell management and the owners of the applications
4. Say when the next news comes, for example every 30 minutes. Keep to it, **also without news**

## 1. Is It Safe?

- [ ] Old site is off, or fully cut off from users **and** storage. Who checked it, and how?
- [ ] The copy at the second site is clean
- [ ] How old is the copy? This data will be lost. **The owner knows and agrees**
- [ ] Write access is only on one side

**Not sure? Stop**, and call the vendor.

## 2. Network, Sign-In, Management

In this order. Nothing else works without it:

- [ ] Network and firewall rules at the second site
- [ ] **Time, DNS, and a domain controller**
- [ ] vCenter, and NSX if you use it
- [ ] The backup and recovery programs

## 3. Storage and Data

- [ ] Two people compare the plan with the real names and numbers
- [ ] Do the vendor's steps: [Failover](../failover/index.md)
- [ ] The hosts see all disks. ESXi sees a datastore as a *copy*? **Don't force it**, while the original could come back
- [ ] Restore from backup what isn't replicated

## 4. Servers and Applications

- [ ] Start in the order of your list: **databases, then the programs in the middle, then the websites**
- [ ] The owners test, not only IT
- [ ] Only then: send users and customers there, with DNS or the load balancer

## Does It Really Work?

Write down who checked it, and when.

| What | How |
|---|---|
| Sign-in | `nltest /dsgetdc:<domain> /force` shows a server at the second site |
| DNS | `nslookup <name> <dns-server>` gives the new address |
| vCenter | you can sign in, and all hosts are connected |
| Storage | every disk has all its paths |
| Database | the **newest entry** has the time that you expect |
| Application | the owner does a real task |
| From outside | try it with a phone, without the company Wi-Fi |
| Backup | **one new backup has finished** |
| Monitoring | a test alarm arrives |

## 5. Work From There

- [ ] Backups and monitoring run at the second site
- [ ] The old site is still off. **If power comes back, its servers must not start alone**
- [ ] Nobody turns replication around without approval
- [ ] People get rest. Plan shifts for more than one day

## The Way Back

This is a **planned** change, days or weeks later. No hurry.

1. The old site is repaired **and tested**
2. Decide which copy is the right one. Protect both. **Turning replication around overwrites the old site**
3. Let it copy, until both are the same
4. Tell everybody the time
5. **Stop all work** at the second site. Wait until the last copy has succeeded
6. Do the vendor's steps: [Failback](../failback/index.md)
7. Do all the checks above again
8. Backups and monitoring back to normal

## Afterwards

Meet within a few days:

- How long did it take, and how much data was lost? Was that as planned?
- What was missing in this runbook? **Change it now**
- Who does what until when?

And test it once a year: [Recovery Testing](../../recovery-testing/index.md). Only a test shows the real time.

## See also

- [Failover](../failover/index.md)
- [Failback](../failback/index.md)
- [DR Design](../../dr-design/index.md)
- [Health Checks](../../health-checks/index.md)
