---
tags:
  - operations
  - veeam
  - disaster-recovery
description: "Plan, test and run disaster recovery with Veeam Recovery Orchestrator: plan types, readiness checks, DataLabs, roles, reports, failover and failback."
---
# Veeam — Recovery Orchestrator and DataLabs

<div class="kb-summary">
Write your disaster plan once, test it often, and run it with one click.

*Applies to: Veeam Recovery Orchestrator 13*
</div>

```d2
direction: right
a: "1. Plan"
b: "2. Readiness\ncheck"
c: "3. Malware\nscan"
d: "4. DataLab\ntest"
e: "5. Run"
a -> b -> c -> d -> e
d -> a: "fix"
```

!!! note "What was checked"
    The facts come from Veeam's guides, read in December 2026. **Nothing was run on a real Veeam server.** Each section links to its source. Try everything on a test system first.

Veeam Backup & Replication makes the backups and replicas. **Orchestrator** decides what starts when, tests it, and writes the proof.

## Before you begin

- **Access:** a role in Orchestrator. See [Roles](#roles)
- **Changes:** checks and DataLab tests don't touch production. **Running a plan does.** Only do it in a real disaster, or in an agreed exercise
- **Backups first:** a plan can only recover what already has a good backup or replica

## Plan Types

| Plan | Starts from | Recovers to |
|---|---|---|
| Replica | vSphere replicas | vSphere |
| CDP replica | vSphere CDP replicas | vSphere |
| Restore | Backups of vSphere VMs | vSphere or Hyper-V |
| Restore | Backups of Hyper-V VMs | Hyper-V |
| Restore | Agent backups | vSphere |
| Storage | Copies made by NetApp or HPE storage | vSphere |
| Cloud | Backups of VMs or agents | Azure |

Source: [Recovery plans](https://helpcenter.veeam.com/docs/vro/userguide/recovery_plans_overview.html)

## The Parts

| Part | What it is |
|---|---|
| Orchestrator server | Windows Server with a web page. It has its **own Veeam ONE** inside |
| Agent | Goes on each Veeam Backup & Replication server |
| Recovery location | Where machines start: hosts, storage, or Azure |
| Recovery group | A list of machines. Most are made for you, from jobs, tags and datastores |
| Scope | Who may use which groups, locations and labs |
| DataLab | A closed network for tests |

**Before you install:**

- **Not** on a machine that already runs Veeam ONE
- **Not** on a domain controller, on Windows Server Core, or next to Enterprise Manager
- The Veeam server must run 12.3 or later. Some new functions need 13.2
- It connects to vCenter, not directly to ESXi
- No NAT between Orchestrator and the Veeam server
- SQL Server Express is for tests only
- Each connected Veeam server needs the Enterprise or Enterprise Plus edition

**Each machine in a plan or a lab group uses one license**, no matter how many plans contain it. This is also true if it has no backup yet.

Source: [Architecture](https://helpcenter.veeam.com/docs/vro/userguide/solution_architecture.html), [Requirements](https://helpcenter.veeam.com/docs/vro/userguide/system_requirements.html), [Locations](https://helpcenter.veeam.com/docs/vro/userguide/recovery_locations_overview.html), [Groups](https://helpcenter.veeam.com/docs/vro/userguide/inventory_groups_overview.html), [Licenses](https://helpcenter.veeam.com/docs/vro/userguide/licensed_objects.html)

## Roles

| | Administrator | Plan Author | Plan Operator |
|---|---|---|---|
| Change the system | Yes | No | No |
| Make and edit plans | Yes | Yes | No. Can only reset them |
| Check plans | Yes | Yes | Yes |
| Test and scan plans | Yes | Yes | Only enabled plans |
| **Run plans** | Yes | **No** | Only enabled plans |

**A Plan Author can't start a recovery.** Make sure that someone on call is a Plan Operator.

Source: [Roles](https://helpcenter.veeam.com/docs/vro/userguide/roles.html)

## Is the Plan Ready?

| Step | What it proves | How often |
|---|---|---|
| Readiness check | Servers are online, backups exist, passwords and settings are there | Each day by itself, for enabled plans |
| Malware scan | The restore points look clean | Before a test, or while the plan runs |
| DataLab test | **The machines really start** | On a schedule that you set |

| State | Meaning |
|---|---|
| **NEEDS VERIFIED** | Never checked, or changed since the last check |
| **NOT VERIFIED** | A check, scan or test failed |
| **VERIFIED** | A check, scan or test passed |

!!! warning "VERIFIED can mean only the quick check"
    The daily readiness check is enough for **VERIFIED**. Look at the date of the last **DataLab test**, too.

Also run a readiness check after you make or edit a plan, after a DataLab test, and after changes in vSphere.

**Limits of the malware scan:** scanning with antivirus or YARA works for restore and cloud plans. For replica plans, Orchestrator only looks at marks that Veeam has already set. Storage plans can't be scanned.

Source: [Readiness check](https://helpcenter.veeam.com/docs/vro/userguide/running_readiness_check.html), [Plan states](https://helpcenter.veeam.com/docs/vro/userguide/states_modes_restore.html), [Malware scan](https://helpcenter.veeam.com/docs/vro/userguide/malware_scan_overview.html)

## Test in a DataLab

1. In the Veeam console, make a **virtual lab**. Use the Veeam server that makes the backups or replicas of this plan
2. In Orchestrator, give the lab to the right scope
3. Make a **lab group** with what the machines need. **Most need a domain controller**, with an IP address that fits the recovery site
4. Start the test, or plan it
5. Read the report, fix the plan, and test again

- The plan must be **ENABLED** or **DISABLED**, and nobody may be editing it
- You can leave a lab running, for example to try updates
- A DataLab isn't one of the steps that Veeam lists for cloud plans. **Do a trial restore to Azure for those**

Source: [DataLabs](https://helpcenter.veeam.com/docs/vro/userguide/datalab_overview.html), [Cloud plans](https://helpcenter.veeam.com/docs/vro/userguide/cloud_plans_overview.html)

## Run a Plan

| Plan | You can |
|---|---|
| Replica, CDP replica | Run, halt, undo, reset, fail back |
| Storage | Run, halt, undo, reset |
| Restore, cloud | Run, halt, reset. **No undo** |

**After a failover to replicas, choose one:**

| Choice | Result |
|---|---|
| **Permanent failover** | The replica becomes the real machine. Its restore points are deleted, and the old VM leaves the replication job |
| **Failback** | Back to the original or to a new place. Then **Commit failback**, or **Undo** it |

- A plan can only be edited when it's **DISABLED**
- While a plan runs, changes in vSphere don't reach it
- After a storage failover, the plan stays **IN-USE**. **Reset** it before you check, test or run it again

Source: [Replica plans](https://helpcenter.veeam.com/docs/vro/userguide/replica_plans_overview.html), [Failover and failback](https://helpcenter.veeam.com/docs/vro/userguide/failover_failback_replica.html), [Storage plans](https://helpcenter.veeam.com/docs/vro/userguide/storage_plans_overview.html), [Restore plans](https://helpcenter.veeam.com/docs/vro/userguide/restore_plans_overview.html)

## If the Main Veeam Server Is Lost

Orchestrator can switch to a second Veeam server in a separate place, the *clean room*. Backups are copied there, to an immutable repository.

- Restores work only from **vSphere backups** there, not from agent backups
- Tape can't be used
- You can't test replicas in a DataLab there

Source: [Clean room](https://helpcenter.veeam.com/docs/vro/userguide/infrastructure_clean_room.html)

## Reports

| Report | Use it to |
|---|---|
| Plan definition | See the settings, and what was changed |
| Readiness check | See what would stop the plan |
| DataLab test | Prove that the machines started |
| Plan execution | Show what happened in a real recovery |
| Malware scan | See the scan results |
| Audit | See all activity in a period |

Reports are PDF files, and Orchestrator can email them. Each one starts with your **template**. Copy the default template, and put your contacts and rules there.

Source: [Reports](https://helpcenter.veeam.com/docs/vro/userguide/generating_reports.html)

## See also

- [Backup — DR Operations](../../../../dr-operations/index.md)
- [Backup and Restore](../backup-restore/index.md)
- [Veeam ONE](../veeam-one/index.md)
