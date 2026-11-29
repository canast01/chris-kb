---
tags:
  - netbackup
  - troubleshooting
search:
  boost: 1.5
---
# NetBackup — Common Issues

```bash
# Check NetBackup processes (including bpcd) on the client
bpps -x | grep bpcd

# Test connectivity from primary/media server to the client PBX port
nc -zv <client-hostname> 1556

# Test bpcd connectivity with NetBackup itself (run on the primary or media server)
bptestbpcd -client <client-hostname>

# Review legacy bpcd / bpbrm debug logs (directories must exist; names are <user>.<mmddyy>_<nnnnn>.log)
ls -lt /usr/openv/netbackup/logs/bpcd/ /usr/openv/netbackup/logs/bpbrm/
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665732-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667804-172138819 and https://docs.cohesity.com/docs/netbackup/11.1/80731497-171082245-0/v124789636-171082245 and https://docs.cohesity.com/docs/netbackup/11.2.0.1/86063237-173772185-0/v40601393-173772185
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpcd` not in the process list | Restart the NetBackup client services on the client and verify the NetBackup installation is complete. |
    | `nc: connect ... failed: Connection refused` | Verify PBX port 1556 (and vnetd 13724 if Resilient Network is used) is open between the servers and the client, and that PBX is running on the client. |
    | `ls: cannot access '/usr/openv/netbackup/logs/bpcd/'` | Legacy debug log directories are not created by default; create them with `mklogdir` (or `mkdir`) and reproduce the problem. |
```bash
# Check catalog backup images written in the last 24 hours
bpimagelist -hoursago 24 -policy <catalog-policy> -U

# Force an immediate hot catalog backup
bpbackupdb -p <catalog-policy> -s <schedule>

# Check catalog consistency (0 = quick, 2 = most in-depth)
bpdbm -consistency 0
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14662243-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14659710-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660975-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
        | `bpbackupdb`: policy not found | Verify the policy name exists with `bppllist` and use the exact policy name without extra characters. |
    | `bpdbm` not responding | Check that bpdbm is up with `bpdbm -alive`. |
```bash
# List all storage units
bpstulist -U

# Check disk pool usage (MSDP)
nbdevquery -listdp -stype PureDisk -U

# Expire an image to reclaim space
bpexpdate -backupid <backup-id> -d 0

# Run image cleanup to delete expired images now
bpimage -cleanup -allclients
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667404-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661605-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14662057-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpstulist: command not found` | Run it on a NetBackup server with the full path `/usr/openv/netbackup/bin/admincmd/bpstulist`. |
        | `bpimage -cleanup: No images to process` | Verify that expired images exist by running `bpimagelist -hoursago 24 -U` first; if none exist, ensure `bpexpdate` completed successfully and images were actually marked for expiration. |
```bash
# Check MSDP storage usage (run on the MSDP storage server)
/usr/openv/pdde/pdcr/bin/crcontrol --dsstat

# Check the disk pool state and capacity from the primary server
nbdevquery -listdp -stype PureDisk -U
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.0/25074086-168257404-0/v33187953-168257404 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> verify_resolution: investigate
diagnostic_flow -> resolution
verify_resolution -> resolution
```

## Diagnostic Flow

```d2
direction: right

S: "What is the symptom?" {shape: rectangle}
A: "Status 25 — client connect refused" {shape: rectangle}
B: "Media manager volume busy" {shape: rectangle}
C: "Catalog backup failed" {shape: rectangle}
D: "Policy class mismatch" {shape: rectangle}
E: "Master / media server connectivity loss" {shape: rectangle}
A1: "A1" {shape: rectangle}
A2: "Check client services; verify PBX port 1556\nopen — see Before you begin" {shape: rectangle}
A3: "Check bpbrm and bpcd logs for TLS or host ID error" {shape: rectangle}
B1: "B1" {shape: rectangle}
B2: "Check ltid process and tpconfig -d — see Before\nyou begin" {shape: rectangle}
B3: "Check for volume in use by another job; wait or\ncancel conflicting job" {shape: rectangle}
C1: "C1" {shape: rectangle}
C2: "Check MSDP pool and STU free space — see Before\nyou begin" {shape: rectangle}
C3: "Run bpdbm -consistency and force catalog backup\nwith bpbackupdb" {shape: rectangle}
D1: "D1" {shape: rectangle}
D2: "Correct policy type in NetBackup console to match\nclient OS" {shape: rectangle}
D3: "Check schedule type and retention level for the policy" {shape: rectangle}
E1: "E1" {shape: rectangle}
E2: "Restart NetBackup services on master and check\nfirewall rules" {shape: rectangle}
E3: "Check NBU CA host ID certificate validity on media\nserver" {shape: rectangle}

S -> A
S -> B
S -> C
S -> D
S -> E
A1 -> A2
A1 -> A3
B1 -> B2
B1 -> B3
C1 -> C2
C1 -> C3
D1 -> D2
D1 -> D3
E1 -> E2
E1 -> E3
```

---

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Netbackup — Diagnostics](../diagnostics/)
- [Netbackup — Escalation](../escalation/)
- [Netbackup — Health Checks](../../operations/health-checks/)
