---
tags:
  - netbackup
  - operations
description: "Health Checks reference covering Daily Check Flow, Daily Checklist, Job Monitoring, Validation."
---
# NetBackup — Health Checks

<div class="kb-summary">
Health Checks reference covering Daily Check Flow, Daily Checklist, Job Monitoring, Validation.

*Applies to: NetBackup 11.x (commands checked against the 11.2 Commands Reference Guide)*
</div>

```d2
direction: right

begin_checks: "Begin Checks" {shape: oval}
run_this_routine: "Run This Routine" {shape: rectangle}
daily_check_flow: "Daily Check Flow" {shape: rectangle}
daily_checklist: "Daily Checklist" {shape: rectangle}
job_monitoring: "Job Monitoring" {shape: rectangle}
validation: "Validation" {shape: rectangle}
verify: "Verify" {shape: rectangle}
generate_report: "Generate Report" {shape: oval}

begin_checks -> run_this_routine
run_this_routine -> daily_check_flow
daily_check_flow -> daily_checklist
daily_checklist -> job_monitoring
job_monitoring -> validation
validation -> verify
verify -> generate_report
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run these commands on the NetBackup Primary Server each morning for a complete health snapshot.

1. **NBU services status** — confirm all NetBackup daemons/services are running:
   ```bash
   bpps -x
   ```
2. **Job activity summary** — review active and queued job counts:
   ```bash
   bpdbjobs -summary
   ```
3. **Backup status (last 24 h)** — review the backup status report for non-zero status codes:
   ```bash
   bperror -backstat -hoursago 24 -U
   ```
4. **Media server connectivity** — test connectivity to each media server (repeat per host):
   ```bash
   bptestbpcd -host <media-server>
   ```
5. **Storage unit configuration** — list all storage units:
   ```bash
   bpstulist -U
   ```
6. **MSDP pool status** — check dedup pool free space:
   ```bash
   nbdevquery -listdp -U
   ```
7. **Client connectivity sample** — spot-check critical clients (repeat per host):
   ```bash
   bptestbpcd -client <client>
   ```
8. **Catalog backup recency** — confirm the catalog policy wrote an image in the last 24 h:
   ```bash
   bpimagelist -hoursago 24 -policy <catalog-policy> -U
   ```
9. **Policy compliance** — verify a critical policy wrote backup images in the last 24 h:
   ```bash
   bpimagelist -hoursago 24 -policy <critical-policy> -U
   ```
10. **License check** — confirm licensing status in the NetBackup web UI.

## Daily Check Flow

## Daily Checklist

Run these checks each morning to confirm a healthy NetBackup environment.

- [ ] `bpdbjobs -summary` — review totals; zero failed is the target
- [ ] `bperror -backstat -hoursago 24 -U` — investigate each non-zero status
- [ ] Confirm catalog backup job completed successfully
- [ ] `nbdevquery -listdp -U` — check used vs available capacity on all disk pools
- [ ] `nbemmcmd -listhosts` — verify all media servers are registered and reachable
- [ ] OpsCenter / Admin Console — review any active alerts

**Weekly**

- Verify tape media inventory if tape library in use (`tpconfig -d`, `vmquery -a -b`)
- Review policy schedule calendar for upcoming full backup windows
- Confirm deduplication ratio on OST storage units (Data Domain DDOS UI)

## Job Monitoring

Use this section for practical NetBackup job monitoring notes, checks, troubleshooting, commands, change notes, and field references.

### Common checks

- Confirm current health
- Review active alerts
- Check recent changes
- Confirm dependencies
- Check logs, events, and monitoring
- Capture current state before changes

### Incident notes

Capture:

- Symptom
- Start time
- Impact
- System or service name
- Error message
- What changed
- What was checked
- Next action

### Change notes

- Confirm change approval
- Confirm maintenance window
- Confirm rollback plan
- Capture current state
- Make one change at a time
- Validate after the change

### Useful commands

Add tested commands here.

### Known issues

Add known issues here as they come up.

## Validation

Use this section for practical NetBackup Validation notes, checks, troubleshooting, commands, change notes, and field references.

### Common checks

- Confirm current health
- Review active alerts
- Check recent changes
- Confirm dependencies
- Check logs, events, and monitoring
- Capture current state before changes

### Incident notes

Capture:

- Symptom
- Start time
- Impact
- System or service name
- Error message
- What changed
- What was checked
- Next action

### Change notes

- Confirm change approval
- Confirm maintenance window
- Confirm rollback plan
- Capture current state
- Make one change at a time
- Validate after the change

### Useful commands

Add tested commands here.

### Known issues

Add known issues here as they come up.

---

## Verify

- No jobs in `Failed` or `Incomplete` state in Activity Monitor
- Catalog backup completed within the last 24 hours
- Media server disk pool utilisation is below 85%
- Client connectivity test passes for all protected servers

---

## See also

- [Netbackup — Procedures](../procedures/)
- [Netbackup — CLI Reference](../cli-reference/)
- [Netbackup — Common Issues](../../troubleshooting/common-issues/)
