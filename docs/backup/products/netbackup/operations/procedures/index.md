---
tags:
  - netbackup
  - operations
description: "NetBackup operational procedures: creating and tuning backup policies, storage unit configuration, schedule management, and deduplication pool maintenance."
---
# NetBackup — Procedures

<div class="kb-summary">
NetBackup operational procedures: creating and tuning backup policies, storage unit configuration, schedule management, and deduplication pool maintenance.

*Applies to: NetBackup 11.x (commands checked against the 11.2 Commands Reference Guide)*
</div>

```d2
direction: right

backup_policies: "Backup Policies" {shape: rectangle}
run_an_adhoc_backup: "Run an Ad-Hoc Backup" {shape: rectangle}
restore_files_bprestore: "Restore Files (bprestore)" {shape: rectangle}
check_job_status: "Check Job Status" {shape: rectangle}
expire_a_backup_image: "Expire a Backup Image" {shape: rectangle}
import_a_backup_from_tape_catalog_re: "Import a Backup from Tape (Catalog Recovery)" {shape: rectangle}

backup_policies -> run_an_adhoc_backup
run_an_adhoc_backup -> restore_files_bprestore
restore_files_bprestore -> check_job_status
check_job_status -> expire_a_backup_image
expire_a_backup_image -> import_a_backup_from_tape_catalog_re
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup Policies

Use this section for practical NetBackup Policies notes, checks, troubleshooting, commands, change notes, and field references.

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

## Run an Ad-Hoc Backup

`bpbackup -i -p <policy> -h <client> -s <schedule>` starts an immediate manual backup of a client in a policy (or use **Backup now** for the policy in the web UI).

```bash
bpbackup -i -p <policy> -h <client> -s <schedule>
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14659534-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpbackup: policy '<policy>' not found` | Verify the policy name exists in NetBackup Admin Console or use `bppllist` to list available policies. |
    | `bpbackup: client '<client>' is not associated with policy '<policy>'` | Add the client to the policy's client list in NetBackup Admin Console or verify the client hostname matches exactly (case-sensitive). |
    | `bpbackup: cannot connect to master server` | Ensure the NetBackup primary server is running and reachable; check network connectivity and verify the `SERVER` entries in `/usr/openv/netbackup/bp.conf`. |
## Restore Files (bprestore)

`bprestore -C <client> -p <policy> -s <start-date> -e <end-date> <file-list>` — restores to the original path (`-s`/`-e` bound the backup date range).

```bash
bprestore -C <client> -p <policy> -s <start-date> -e <end-date> <file-list>
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14666184-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bprestore: client '<client>' not found in policy '<policy>'` | Verify the client name matches exactly in the NetBackup policy configuration and use the correct FQDN if required. |
    | `bprestore: invalid time format '<start-time>'` | Use the correct time format (typically `mm/dd/yyyy HH:MM:SS`) as specified in your NetBackup documentation. |
    | `bprestore: no backup images found for the specified time range` | Confirm that backups actually ran during the specified time window by checking the NetBackup Activity Monitor or job logs. |
## Check Job Status

`bpdbjobs -summary` for counts; `bpdbjobs -report -jobid <id> -all_columns` for detail; `bperror -backstat -hoursago 24` for errors.

```bash
bpdbjobs -summary
bpdbjobs -report -jobid <id> -all_columns
bperror -backstat -hoursago 24
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660746-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661397-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpdbjobs: command not found` | Ensure the NetBackup client or master server is installed and /usr/openv/netbackup/bin is in your PATH. |
    | Status 12 (`file open failed`) | Verify file permissions on the backup source and ensure the NetBackup client process has read access to all backup paths. |
## Expire a Backup Image

!!! danger "Expiring a backup could mean you lose it"
    **Don't expire backups just to free up space.** With the backup team, data owner **and a second person**, check the exact backup ID and every copy. Check legal holds, how long it must be kept and whether other backups depend on it. Test a restore from another copy in a safe, separate place. Get approval, and follow the NetBackup guide for your version. **If the wrong backup was expired, contact the backup team and NetBackup support immediately.** Ask whether to pause clean-up jobs. Don't expire, import, overwrite or clean up anything else unless support tells you to. This is general safety guidance. It wasn't checked against a NetBackup guide.

`bpexpdate -backupid <id> -d 0` — marks image expired; storage reclaimed at next image cleanup.

```bash
bpexpdate -backupid <id> -d 0
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661605-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpexpdate: invalid backup ID format` | Verify the backup ID exists and is in the correct format by running `bpimagelist -backupid <id>` first. |
    | `bpexpdate: insufficient permissions` | Run the command as root or a user with NetBackup administrative privileges. |
## Import a Backup from Tape (Catalog Recovery)

Phase 1: `bpimport -create_db_info -id <media_id>` reads the media and creates catalog information; Phase 2: `bpimport -Bidfile <bidfile>` imports the selected images.

```bash
# Phase 1 - read the media and build catalog information
bpimport -create_db_info -id <media_id>

# Phase 2 - import the images listed in a backup ID file
bpimport -Bidfile <bidfile>
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14662768-172138819
```

## Manage Tape Media

`vmupdate -rt tld -rn <robot_number>` — inventory a robot and update the volume configuration; `vmchange -p <pool_number> -m <media_id>` — move media to another volume pool.

```bash
# Inventory a TLD robot and update the volume configuration
vmupdate -rt tld -rn <robot_number>

# Move media to another volume pool (pool index from vmpool -listall)
vmchange -p <pool_number> -m <media_id>
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14674674-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14673657-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vmupdate` cannot reach the robot | Confirm the robot number and type with `tpconfig -d` and that the robot is up. |
    | `vmchange: error: Media <media-id> is in use or locked` | Wait for any active backup jobs to complete or check media status with `vmquery -m <media-id>` before attempting the move. |
## Configure a New Policy

`bppolicynew <policy-name>` → `bpplclients <policy-name> -add <client> <hardware> <os>` → `bpplsched <policy-name> -add <sched_label> -st <FULL|INCR|CINC>`.

```bash
bppolicynew <policy-name>
bpplclients <policy-name> -add <client> <hardware> <os>
bpplsched <policy-name> -add <sched_label> -st FULL
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665633-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14664482-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665154-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bppolicynew: policy <policy-name> already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `bpplclients: client <client> not found in NetBackup client list` | Verify the client hostname is registered in NetBackup and reachable via DNS or add it to the master server's hosts file. |
    | `bpplsched: invalid schedule type <sched-type>` | Use a valid `-st` value: `FULL`, `INCR` (differential incremental), `CINC` (cumulative incremental), `TLOG`, `UBAK` or `UARC`. |
## Check MSDP Dedup Pool Health

`nbdevquery -listdp -U` — check disk pool capacity and usage; `/usr/openv/pdde/pdcr/bin/crcontrol --dsstat` — MSDP storage usage detail (run on the MSDP storage server).

```bash
nbdevquery -listdp -U
/usr/openv/pdde/pdcr/bin/crcontrol --dsstat
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819 and https://docs.cohesity.com/docs/netbackup/11.0/25074086-168257404-0/v33187953-168257404
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `nbdevquery: command not found` | Ensure NetBackup client is installed and /usr/openv/netbackup/bin is in your PATH, or run with full path `/usr/openv/netbackup/bin/nbdevquery`. |
    | `crcontrol` cannot connect to the deduplication engine | Run it on the MSDP storage server and confirm the deduplication services (`spoold`, `spad`) are running with `bpps -x`. |
## Collect Debug Logs for Support

`vxlogcfg -a --prodid 51216 --orgid Default -s DebugLevel=1 DiagnosticLevel=6` — raise unified logging levels; `tar czf /tmp/nbu-logs.tgz /usr/openv/netbackup/logs/` — collect legacy logs (prefer `nbsu` for support cases).

```bash
vxlogcfg -a --prodid 51216 --orgid Default -s DebugLevel=1 DiagnosticLevel=6
tar czf /tmp/nbu-logs.tgz /usr/openv/netbackup/logs/
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2.0.1/86063237-173772185-0/v40601087-173772185
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vxlogcfg: command not found` | Use the full path `/usr/openv/netbackup/bin/vxlogcfg`. |
    | `tar: /usr/openv/netbackup/logs/: Cannot open: Permission denied` | Run the command with `sudo` or as the root user, since NetBackup log directories typically require elevated privileges. |
---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Netbackup — Health Checks](../health-checks/)
- [Netbackup — CLI Reference](../cli-reference/)
- [Netbackup — Common Issues](../../troubleshooting/common-issues/)
