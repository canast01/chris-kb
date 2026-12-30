---
tags:
  - operations
  - veeam
  - monitoring
description: "Use Veeam ONE to watch Veeam and vSphere: parts, alarms, automatic fixes, log analysis, reports, dashboards and the Threat Center."
---
# Veeam — Veeam ONE

<div class="kb-summary">
Veeam ONE watches your backups and virtual machines, warns you, and makes reports.

*Applies to: Veeam ONE 13*
</div>

```d2
direction: right
s: "vCenter, Hyper-V,\nVeeam servers"
o: "Veeam ONE\nServer"
c: "Veeam ONE Client:\nlive view, alarms"
w: "Web Client:\nreports, dashboards"
s -> o: "data"
o -> c
o -> w
o -> s: "fixes"
```

!!! note "What was checked"
    The facts come from Veeam's guides, read in December 2026. **Nothing was run on a real Veeam server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** an account in Veeam ONE, and one that can read vCenter and the Veeam servers
- **Changes:** reports and dashboards only read. **Alarm fixes can change VMs, jobs and snapshots**
- **Order:** connect the Veeam servers and vCenter first. Without vCenter, some reports are incomplete

## The Parts

| Part | What it does |
|---|---|
| Veeam ONE Server | Collects the data and stores it |
| Veeam ONE Client | Live view, alarms and performance charts |
| Web Client | Reports, dashboards and the Threat Center |
| Monitoring database | Microsoft SQL Server |
| Reporting database | PostgreSQL |
| Veeam Analytics service | Runs on each Veeam server. Collects logs and **runs the fixes** |

For small and medium sites, put everything on one machine. For big sites, use several.

**Live view and reports don't have the same age.** The Client shows live data. The Web Client collects data on weekdays at 3:00, so a report can miss today's changes. You can change that schedule.

Source: [Architecture](https://helpcenter.veeam.com/docs/one/userguide/architecture.html), [Deployment](https://helpcenter.veeam.com/docs/one/userguide/deployment_scenarios.html), [Data collection](https://helpcenter.veeam.com/docs/one/userguide/data_collection_schedule.html)

## Alarms

Many alarms are ready to use. Make your own only if something is missing:

1. Choose the object type
2. Give it a name and general settings
3. Set the rule and the severity
4. Choose where it applies
5. Choose what happens, such as a script
6. Set when it stays quiet
7. Describe it, and save

A script runs **on the Veeam ONE server**, and its service account must be able to reach the file. Veeam ONE can pass values to it:

| Value | Meaning |
|---|---|
| `%1` | Alarm name |
| `%2` | Affected node |
| `%3` | Date and time |
| `%4` | Alarm status |
| `%5` | Affected object |
| `%6` | ID of this alarm on this node |

Source: [Create an alarm](https://helpcenter.veeam.com/docs/one/userguide/create_alarms.html), [Alarm actions](https://helpcenter.veeam.com/docs/one/userguide/alarm_actions.html)

## Automatic Fixes

Some alarms come with a fix (*remediation action*). These are examples:

| Alarm | Fix |
|---|---|
| Job disabled | Turn the job on |
| VM with no backups | Add the VM to a backup job |
| Orphaned VM backup snapshot | Delete the snapshot that a job left behind |
| Latest snapshot age | **Delete the newest snapshot** |
| Suspicious incremental backup size | Test the backup with SureBackup |
| Potential infrastructure malware activity | **Disconnect the VM from the network** |
| Primary node of a Veeam HA cluster | **Fail over** |

- **Manual** is the default for these. Nothing happens until you approve it
- **Automatic** runs it at once
- Veeam ONE tries 3 times. If it works, the alarm becomes **Acknowledged**. If not, it stays active
- For fixes on a Veeam server, the Analytics service must run there

!!! warning "Be careful with Automatic"
    A fix can delete a snapshot that someone still needs, or cut a server off. Start with **Manual**. Use **Automatic** only for safe fixes, such as turning a job on again.

Source: [How fixes work](https://helpcenter.veeam.com/docs/one/userguide/remediation_actions.html), [List of alarms with fixes](https://helpcenter.veeam.com/docs/one/userguide/appendix_remediation.html)

## Find Known Problems in the Logs

*Veeam Intelligent Diagnostics* reads the logs of your Veeam servers and compares them with known problems. If one fits, you get an alarm with advice.

1. Install the Analytics service on each Veeam server
2. Update the *signatures*, which is the list of known problems
3. Plan the log analysis, or start it by hand

Source: [Intelligent Diagnostics](https://helpcenter.veeam.com/docs/one/userguide/intelligent_diagnostics.html)

## Reports

| Question | Report |
|---|---|
| Which VMs have no good backup? | **Protected VMs** |
| When is the repository full? | **Capacity Planning for Backup Repositories** |
| What was protected on a certain day? | **Workload Protection History** |

**Protected VMs** calls a VM *protected* if at least one good backup or replica is inside your RPO. **Set the RPO first.** For daily backups, use 1 day.

**Capacity Planning** works with the past use of the space. For a new repository, the number of days left is only a rough guess.

**Send a report by schedule:**

1. Web Client > **Report Catalog**, and open the report
2. Choose the settings, then **Schedule**
3. Give it a name and a folder
4. Set the time, and choose email, disk or network share

You can only plan **saved** reports. This way saves it for you.

Source: [Protected VMs](https://helpcenter.veeam.com/docs/one/userguide/protected_vms.html), [Capacity planning](https://helpcenter.veeam.com/docs/one/userguide/capacity_planning_for_repositories.html), [Schedule reports](https://helpcenter.veeam.com/docs/one/userguide/schedule_reports.html)

## Dashboards

A dashboard is a page of small charts (*widgets*). Veeam gives you some for backup, vSphere and Hyper-V. To make your own, create a dashboard, then add widgets.

**Share it in two ways:**

- **Public access:** other Veeam ONE users can open it. This is on for Veeam's own dashboards
- **Direct link:** for people or a web portal. **Reset Link** makes the old link stop working

You can also send a dashboard by schedule.

Source: [Dashboards](https://helpcenter.veeam.com/docs/one/userguide/dashboards.html), [Make your own](https://helpcenter.veeam.com/docs/one/userguide/create_custom_dashboards.html), [Share](https://helpcenter.veeam.com/docs/one/userguide/share_dashboard.html)

## Threat Center

One page that shows how safe your backups are:

| Widget | Shows |
|---|---|
| Data Platform Scorecard | Scores for security settings, recovery health, protection and immutable backups |
| Malware Detections | Where malware was found, on a map |
| RPO Anomalies | What missed its RPO |
| SLA Compliance Overview | Success for each day. Click a day for details |

**Connect vCenter or Hyper-V too.** Without them, VMs can't be judged here. A VM that you excluded in the Client is hidden here as well.

Source: [Threat Center](https://helpcenter.veeam.com/docs/one/userguide/data_protection_platform.html)

## See also

- [Morning Health Check](../morning-health-check/index.md)
- [Health Checks](../health-checks/index.md)
- [Malware Detection](../../security/malware-detection/index.md)
