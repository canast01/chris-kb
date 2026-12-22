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

# Check catalog consistency (0 = quick, 2 = most in-depth)
bpdbm -consistency 0
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14662243-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14659710-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660975-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpdbm` not responding | Check that bpdbm is up with `bpdbm -alive`. |

!!! danger "Commands that expired backups and started a clean-up removed"
    The old block mixed checks with commands that tried to expire a backup, then run a clean-up for **all clients**. The clean-up could also affect backups that had **already expired**. **If someone used it, contact the backup team and NetBackup support straight away.** Say which backups may be affected, and when it ran. Ask whether to pause other clean-up jobs. **Don't expire, import, overwrite or clean up anything else** unless support tells you to. Keep the logs. If storage is full, ask the backup team, data owners and support how to add or free up space safely **before you remove any backups**. Check copies, legal holds and how long each backup must be kept. Test a restore in a safe, separate place. This is general safety guidance. It wasn't checked against a NetBackup guide.

```bash
# List all storage units
bpstulist -U

# Check disk pool usage (MSDP)
nbdevquery -listdp -stype PureDisk -U
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667404-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661605-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14662057-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpstulist: command not found` | Run it on a NetBackup server with the full path `/usr/openv/netbackup/bin/admincmd/bpstulist`. |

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

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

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
