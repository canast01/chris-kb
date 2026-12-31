---
tags:
  - commvault
  - operations
  - health-checks
description: "A daily, weekly and monthly check for Commvault: jobs, DR backup, MediaAgents, storage, copies, alerts and restore tests."
---
# Commvault — Health Checks

<div class="kb-summary">
What to check each day, week and month, and what a good result looks like.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
j: "Failed jobs"
d: "DR backup"
m: "MediaAgents"
s: "Storage"
a: "Alerts"
j -> d -> m -> s -> a
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Commvault user with view rights is enough
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Run This Routine

Every day, about five minutes. The [check script](../scripts/index.md#check-everything) does the first five for you:

```bash
python3 cv_check.py
```

| # | Where | Good |
|---|---|---|
| 1 | **Monitor > Jobs**, last 24 hours | No failed job without a later good one |
| 2 | The same, job type *DR backup* | *Completed*, less than 24 hours old |
| 3 | **Manage > Infrastructure > MediaAgents** | All online |
| 4 | **Manage > Storage** | All online, less than 80 % full |
| 5 | Alerts | No unread critical one |
| 6 | **Monitor > Jobs**, active | Nothing pending or waiting for hours |

On the CommServe itself:

```bash
commvault -all list
df -h /opt/commvault /var/opt/commvault
```

All services run, and the disks have space. **With less than 25 MB free, Commvault ends jobs by itself.** Long before that, you have a problem.

## Read the Job Status Correctly

| Status | Can you restore everything? | What to do |
|---|---|---|
| Completed | Yes | Nothing |
| Completed With Warning | Yes | Read the reason when you have time |
| Completed With One or More Errors | **Not everything** | Look which files or machines are missing |
| Pending | Not yet. Commvault tries again by itself | Read the reason now |
| Waiting, Queued | Not yet | It waits for a resource, or for another job |
| Failed, Killed | **No** | Solve it today. See [Common Issues](../../troubleshooting/common-issues/index.md) |

More: [All job statuses](https://documentation.commvault.com/11.44/commcell-console/job_status_descriptions.html).

## Each Week

- [ ] **Old backups:** run `cv_old_backups.py`. It finds data without a new good backup
- [ ] **Second copy:** all jobs are copied. Open the plan, and look at the storage policies
- [ ] **Readiness:** read the [CommCell Readiness report](https://documentation.commvault.com/11.44/software/commcell_readiness_report.html)
- [ ] **New machines:** is every new server and virtual machine in a plan?
- [ ] **DR backup:** look on the share itself. Is the newest `SET_` folder there, and in the cloud too?
- [ ] **Security:** open the [Security IQ dashboard](https://documentation.commvault.com/11.44/software/security_iq_dashboard.html)

## Each Month

- [ ] **Restore test:** files, and one machine. See [Prove that it works](../backup-restore/index.md#prove-that-it-works)
- [ ] **Deduplication database:** its backup is new, and the daily [verification](https://documentation.commvault.com/11.44/commcell-console/performing_data_verification_operation_on_deduplicated_data.html) has no errors
- [ ] **Storage:** how many weeks until it's full?
- [ ] **Updates:** is there a new [maintenance release](../../release-notes.md)?
- [ ] **Audit trail:** who changed plans, storage or users? See [Audit trail](https://documentation.commvault.com/11.44/software/viewing_audit_trail.html)
- [ ] **People:** remove accounts that nobody needs

## See also

- [Does the SLA tell the truth?](../plans/index.md#does-the-sla-tell-the-truth)
- [Scripts](../scripts/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
- [Backup and Restore](../backup-restore/index.md)
