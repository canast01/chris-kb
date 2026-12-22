---
tags:
  - dr
description: "Template for a disaster recovery runbook: when to declare a disaster, whom to tell, five phases with owners, checks after recovery, and the way back."
---
# Disaster Recovery Runbook

<div class="kb-summary">
A template for running a disaster recovery, from the decision to the way back. Names, times and limits are **examples**. Replace them with your own, and test them.
</div>

!!! danger "Before any failover or failback, confirm which copy is correct"
    Make sure the copy you're leaving is stopped, or fully cut off from users and storage. Losing contact with it **doesn't prove** it's off. For ransomware or corruption, have security check **both** copies before anyone fails over. Read the [failover](../failover/index.md) or [failback](../failback/index.md) page first. If you aren't sure, stop and get help. This is a general safety rule, not a vendor procedure.

```d2
direction: down

declare: "Declare the incident and get the team together" {shape: rectangle}
protect: "Protect the data at both sites" {shape: rectangle}
safe: "Is the old site stopped or cut off,\nand is the DR copy checked and approved?" {shape: diamond}
help: "Don't fail over\nGet help from the incident lead and vendor" {shape: rectangle}
recover: "Follow the approved recovery steps" {shape: rectangle}
check: "Have the owners check the apps and data" {shape: rectangle}

declare -> protect -> safe
safe -> help: "No or not sure"
help -> safe: "Check again with their help"
safe -> recover: "Yes"
recover -> check
```

## Overview

Use this for the loss of a site or of many systems. For one failed system, use the normal incident process. For ransomware, contain the attack first, then use the [isolated recovery environment](../../ire/index.md). **Failing over can spread it.**

The example times add up to about five hours. If your recovery target is shorter, do steps at the same time or prepare more in advance. Only a [test](../../recovery-testing/index.md) shows the real time.

---

## Activation Criteria

| Situation | Example | Who decides |
|---|---|---|
| **Site lost** | Fire, flood, long power failure, storage that can't be repaired | Head of IT or deputy |
| **Site cut off** | Network outage with no end in sight | Head of infrastructure |
| **One service lost** | An application can't be repaired in place | Service owner with the infrastructure lead |
| **Cyberattack** | Ransomware or an active intruder | Security lead and head of IT **together** |

Use the recovery targets that were agreed for each service, not one target for everything. See [DR Design](../../dr-design/index.md).

> Before declaring a DR event, confirm: (1) the fault is not resolvable within normal incident process, (2) the DR site / backup infrastructure is healthy, and (3) relevant stakeholders have been engaged.

---

## Communication Tree

Every role needs a deputy. Keep the list, and a way to talk that **doesn't depend on your own network, mail or sign-in**. During a cyberattack, assume that the attacker reads your mail and chat.

| Phase | Who to Notify | Method | Owner |
|---|---|---|---|
| **Declaration** | CTO, CISO, VP Infrastructure | Phone call | Incident Commander |
| **Declaration** | Platform Engineering team | Incident call and agreed chat channel | Infrastructure Director |
| **Declaration** | Application owners | Email + phone | Incident Commander |
| **Execution start** | All staff | Prepared message, by a channel that still works | Communications lead |
| **Execution start** | Key customers / SLA holders | Account Manager outreach | Customer Success lead |
| **Progress (every 30 min)** | Stakeholder group | Incident bridge status update | Incident Commander |
| **Recovery complete** | All notified parties | Written update via email | Incident Commander |
| **Post-DR review** | Platform Engineering + Management | Scheduled meeting (48 hrs post-recovery) | Infrastructure Director |

---

## Phased Recovery Procedure

### Phase 0 — Declare and Mobilise (T+0 to T+30 min)

| Step | Action | Owner | Est. Time |
|---|---|---|---|
| 0.1 | Confirm activation criteria met; declare DR event formally | Incident Commander | 5 min |
| 0.2 | Open the incident call and the agreed chat channel | Incident Commander | 5 min |
| 0.3 | Notify communication tree (Declaration phase — see above) | Incident Commander | 10 min |
| 0.4 | Confirm DR site / recovery infrastructure is available and healthy | Lead Platform Engineer | 10 min |
| 0.5 | Assign roles: Network lead, Storage lead, Compute lead, App lead | Infrastructure Director | 5 min |

### Phase 1 — Network and Management Plane (T+30 to T+90 min)

| Step | Action | Owner | Est. Time |
|---|---|---|---|
| 1.1 | Confirm DR site network segments are active; verify firewall rules | Network lead | 15 min |
| 1.2 | Validate DNS resolution at DR site (internal + external) | Network lead | 10 min |
| 1.3 | Power on / verify management infrastructure: vCenter and NSX Manager | Compute lead | 20 min |
| 1.4 | Confirm backup/DR management plane reachable (SRM, Veeam, NetBackup) | Storage lead | 15 min |

### Phase 2 — Storage and Data Recovery (T+90 to T+180 min)

| Step | Action | Owner | Est. Time |
|---|---|---|---|
| 2.1 | Confirm that the primary site is **stopped or fully cut off**, and the DR copy is **clean and approved**. Record what data will be lost. **If you aren't sure, stop** | Storage lead + Incident Commander | Until confirmed |
| 2.2 | After step 2.1 is approved, have two people check the exact plan. Then follow the vendor's steps | Storage lead | Varies |
| 2.3 | Verify datastore mounts at DR site; if ESXi sees a volume as a copy, follow the vendor's steps. **Don't force-mount it** while the original could still be reachable | Storage lead | 15 min |
| 2.4 | Run Veeam / NetBackup restore for any systems not covered by replication | Storage lead | Variable |

### Phase 3 — Compute and Application Recovery (T+180 to T+300 min)

| Step | Action | Owner | Est. Time |
|---|---|---|---|
| 3.1 | Power on VMs in dependency order: domain controllers and DNS → databases → middleware → applications | Compute lead | 30 min |
| 3.2 | Confirm AD replication and DNS are functioning at DR site | Network lead | 15 min |
| 3.3 | Application owners validate each application tier (see Validation Checklist) | App leads | 60 min |
| 3.4 | Redirect external traffic (DNS failover, load balancer cutover) | Network lead | 15 min |
| 3.5 | Confirm monitoring agents reporting to DR-site monitoring stack | Platform Eng | 15 min |

### Phase 4 — Stabilise and Operate from DR (T+300 min onward)

| Step | Action | Owner | Est. Time |
|---|---|---|---|
| 4.1 | Brief all application teams: DR site is now production | Incident Commander | 30 min |
| 4.2 | Confirm backup jobs are running against DR-site workloads | Storage lead | 15 min |
| 4.3 | Check that the old site is still stopped or cut off. **Don't change or reverse replication** without approval and the vendor's steps | Storage lead | Varies |
| 4.4 | Begin 30-minute status update cadence until primary site recovery is scoped | Incident Commander | Ongoing |

---

## Validation Checklist

Run all checks after Phase 3 is complete. Record pass/fail and the name of the engineer who validated each item.

| System / Service | Validation Command / Test | Pass Criteria |
|---|---|---|
| Active Directory | `nltest /dsgetdc:<domain> /force` on a domain member | Returns a DC at the DR site; no LDAP errors |
| DNS resolution | `nslookup <internal-fqdn> <dr-dc-ip>` | Returns the address at the DR site |
| vCenter availability | Browse `https://<dr-vcenter>/ui` | Login succeeds; all hosts visible and green |
| NSX Manager | Browse `https://<dr-nsx-manager>` | All transport nodes connected |
| Storage paths | `esxcli storage nmp device list` on DR ESXi host | All expected LUNs present with Active (I/O) paths |
| Veeam VBR | VBR console → Home → Jobs | No jobs in error; proxy/repo infrastructure green |
| NetBackup | `bpps -a` on the primary server | All core daemons running: such as bprd and bpdbm |
| Primary application | HTTP GET `https://<app-url>/health` | HTTP 200; response body confirms healthy |
| Database tier | Application-specific query or `SELECT 1` via DBA | Returns a result, and the newest record has the expected time |
| External DNS | `dig @8.8.8.8 <public-fqdn>` | Resolves to DR-site public IP |
| TLS certificates | `openssl s_client -connect <app-fqdn>:443 -servername <app-fqdn> </dev/null` | `Verify return code: 0 (ok)` |
| Monitoring | Grafana / monitoring UI | DR-site dashboards active; alert routing confirmed |
| Backup jobs | Veeam / NetBackup job history | At least one successful backup since cutover |

---

## Return-to-Normal Checklist (Failback)

Only begin failback after the primary site is confirmed healthy and capacity has been validated.

| Step | Action | Owner | Notes |
|---|---|---|---|
| F.1 | Confirm primary site infrastructure is fully restored and tested | Infrastructure Director | Do not failback to an untested site |
| F.2 | Work out which copy is correct, protect both, and get approval **before** reversing replication | Storage lead + data owner | Reversing replication can overwrite data at the primary site |
| F.3 | Let replication catch up and check it for errors | Storage lead | A short lag **doesn't prove** that the latest changes were copied |
| F.4 | Schedule failback window; notify all application owners and stakeholders | Incident Commander | Treat as a planned maintenance event |
| F.5 | Stop **all** access to DR and keep it stopped. Follow the vendor's failback steps in order | Storage lead | Check that the final copy **succeeded** before switching. If not, stop |
| F.6 | Validate all services at primary site using the Validation Checklist above | App leads | Run full checklist — do not assume success |
| F.7 | Redirect traffic back to primary site (DNS, load balancers) | Network lead | Verify external resolution before closing the event |
| F.8 | Re-enable standard backup schedules targeting primary site storage | Storage lead | Confirm first backup job completes successfully |
| F.9 | Restore monitoring to primary-site configuration; decommission DR-site monitoring overrides | Platform Eng | Verify alerting is routing correctly |
| F.10 | Hold post-DR review meeting within 48 hours | Infrastructure Director | Document timeline, gaps, action items — update this runbook |

### Post-DR Review Agenda

- Timeline reconstruction: when was the incident detected, declared, and resolved?
- RPO and RTO actuals vs targets — did we meet them?
- What went well and what failed?
- Action items with owners and due dates
- Runbook updates required based on lessons learned

> Update this runbook after every DR event and every annual DR test. Version-control all changes via git.

## See also

- [DR Runbooks](../index.md)
- [Failover](../failover/index.md)
- [Failback](../failback/index.md)
- [DR Design](../../dr-design/index.md)
- [Health Checks](../../health-checks/index.md)
