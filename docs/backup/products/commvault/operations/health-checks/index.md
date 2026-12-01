---
tags:
  - commvault
  - operations
description: "Health Checks reference covering Daily Checklist, Weekly Checks."
---
# Commvault — Health Checks

<div class="kb-summary">
Health Checks reference covering Daily Checklist, Weekly Checks.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

```d2
direction: right

begin_checks: "Begin Checks" {shape: oval}
run_this_routine: "Run This Routine" {shape: rectangle}
daily_checklist: "Daily Checklist" {shape: rectangle}
weekly_checks: "Weekly Checks" {shape: rectangle}
verify: "Verify" {shape: rectangle}
generate_report: "Generate Report" {shape: oval}

begin_checks -> run_this_routine
run_this_routine -> daily_checklist
daily_checklist -> weekly_checks
weekly_checks -> verify
verify -> generate_report
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run these steps each morning for a complete CommVault CommServe health snapshot.

1. **CommServe services** — confirm core services are running:
   - Linux: `commvault -all list`
   - Windows: `net start | findstr /i "commvault"`
2. **Job activity summary** — CommCell Console → Job Controller → count Active / Waiting / Pending jobs; investigate any unexpected Pending or Waiting queue build-up.
3. **Alert console** — CommCell Console → Alerts → review all open Critical and High alerts; acknowledge resolved ones and action any new ones.
4. **MediaAgent connectivity** — verify all MAs show Ready status in CommCell Console → MediaAgents (or Command Center). `qlist mediaagent` lists MediaAgent names only, not their status.
5. **Library and drive status** — CommCell Console → Storage Resources → Libraries → confirm all drives show Online; investigate any Offline or Error state.
6. **Storage policy RPO compliance** — CommCell Console → Storage Policies → review last backup completion time per policy; flag any policy that has not completed within its RPO window.
7. **Failed jobs (last 24 h)** — CommCell Console → Reports → Backup Job Summary → filter Last 24 h + Failed; document each failure with error code and next action.
8. **CommServe disk space** — check host disk usage on the CommServe server:
   - Windows: `C:\Program Files\CommVault\ContentStore` — alert if >80 % used
   - Linux: `/opt/commvault/` — alert if >80 % used
9. **Client connectivity** — list clients and their active state, then run a readiness check on any suspect client:
   ```bash
   qlist client
   qoperation checkready -c <client_name> -sm > checkready_summary.html
   ```
   ```text title="Expected output (vendor documentation example for qlist client)"
    NAME          OS                   ACTIVE
    ----          --                   ------
    spock         Windows Server 2003  Yes
    copper-Irina  Windows Server 2003  No
   ```
   Or CommCell Console → Clients → filter for Offline; investigate any unexpected offline client ([qlist client](https://documentation.commvault.com/11.46/commcell-console/qlist_client.html), [qoperation checkready](https://documentation.commvault.com/11.46/commcell-console/qoperation_checkready.html)).
10. **License usage** — CommCell Console → Control Panel → License Administration → confirm licence capacity is not exceeded and no component licences are expired.

Daily CommVault operations begin in the Job Controller (Command Center or Java GUI) to review all jobs from the previous 24 hours. Failed jobs display a status code — hovering reveals a description, and the job detail view shows phase-level failure logs. MediaAgent connectivity status and library health (if tape is in use) must be checked each morning, as a downed MediaAgent silently prevents any job targeting its storage pools from running. DDB space must be monitored closely; a full DDB causes all deduplication-enabled jobs to fail.

## Daily Checklist

- [ ] Job Controller — review all Failed and Pending jobs from last 24 hours
- [ ] Alert Console — clear or acknowledge resolved alerts; investigate new ones
- [ ] MediaAgent status — all MediaAgents online and communicating with CommServe
- [ ] Library status (if tape) — all drives online; no media errors
- [ ] DDB space — CommCell Console Storage Resources > Deduplication Engines or Command Center storage view; alert if <20% free
- [ ] CommServe DB backup — confirm it completed last night

## Weekly Checks

- Verify auxiliary copy jobs ran successfully for all secondary copy pools
- Review SLA reports in Command Center — identify any clients below SLA threshold
- Run DDB verification on any DDB that has not been verified in the last 7 days

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Commvault — Procedures](../procedures/)
- [Commvault — CLI Reference](../cli-reference/)
- [Commvault — Common Issues](../../troubleshooting/common-issues/)
