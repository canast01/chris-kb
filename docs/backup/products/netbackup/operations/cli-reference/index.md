---
tags:
  - netbackup
  - operations
description: "NetBackup CLI Reference reference covering Master → Media → Client Topology, Restore Operations, Catalog & Media, Client & Policy Management, Error & Log..."
---
# NetBackup CLI Reference

<div class="kb-summary">
NetBackup CLI Reference reference covering Master → Media → Client Topology, Restore Operations, Catalog & Media, Client & Policy Management, Error & Log Analysis.

*Applies to: NetBackup 11.x (commands checked against the 11.2 Commands Reference Guide)*
</div>

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Master → Media → Client Topology

Understanding the three-tier topology is essential before using the CLI — commands execute at the correct tier.

![Master → Media → Client Topology](../../../../../assets/backup-netbackup-operations-cli-reference-mermaid-svg.svg)

Run restores from the CLI. Always verify client name, backup time, and policy before executing.

```bash
# Restore files for a client
bprestore -C <client> -t <policy_type> -L /tmp/restore.log <file_path>

# List backup images (restore points) for a client
bpimagelist -U -client <client>

# Browse backups for a client
bplist -C <client> -t <type> -R /
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14666184-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14662243-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14663383-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bprestore: Client 'prod-web-01' not found in policy` | Verify the client name matches exactly in the NetBackup policy configuration using `bppllist -l`. |
    | `bpimmedia: No images found for client within retention period` | Confirm backups exist for the specified client and check retention policies haven't expired the required image. |
    | `bprestore: Permission denied writing to /tmp/restore.log` | Ensure the NetBackup daemon user has write permissions to the log directory or specify an alternate writable path. |
---

## Catalog & Media

Manage media, catalog verification, and storage unit health.

```bash
# List all storage units
bpstulist

# List storage unit detail
bpstulist -label <stu_name> -U

# List media volumes
vmquery -b -m <media_id>

# List all tape drives
tpconfig -d

# Run a hot catalog backup (catalog policy and schedule)
bpbackupdb -p <catalog_policy> -s <schedule>

# Check catalog consistency (level 0 is the default)
bpdbm -consistency 0
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667404-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14674451-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14672070-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14659710-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660975-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpstulist: command not found` | Ensure NetBackup bin directory is in PATH: `export PATH=$PATH:/usr/openv/netbackup/bin` |
    | `vmquery: Media ID not found` | Verify the media ID exists and is not expired by listing all media with `vmquery -a -b` first. |
---

## Client & Policy Management

Inspect and manage client records and policy assignments.

```bash
# List all clients in the client database
bpclient -All -L

# Show detail for a specific client
bpclient -client <name> -L

# Test bpcd connectivity to a client
bptestbpcd -client <host>

# Report connection times from this host to <host>
bptestnetconn -v -c -H <host>

# List NetBackup servers known to EMM
nbemmcmd -listhosts -nbservers
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v18589574-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667804-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v32448751-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669671-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpclient: client not found` | Verify the client hostname matches exactly in NetBackup Admin Console and check DNS resolution with `nslookup <hostname>`. |
    | `bptestbpcd` cannot connect | Confirm the client's NetBackup services are running (`bpps -x` on the client) and that the firewall allows PBX 1556 (and vnetd 13724 where Resilient Network is used) from the primary and media servers. |
    | `nbemmcmd: invalid option or command not found` | Confirm you are running this command on the NetBackup master server and that the NetBackup binaries are in your PATH with `which nbemmcmd`. |
---

## Error & Log Analysis

Decode errors and review logs.

```bash
# Backup status report for the last 24 hours
bperror -backstat -hoursago 24 -U

# Look up an error code (message and recommended action)
bperror -S <exit_status> -r

# View unified logs for nbpem (originator 116) from the last 24 hours
vxlogview -o 116 -t 24:00:00

# Tail a legacy debug log (file name format: <user>.<mmddyy>_<nnnnn>.log)
tail -f /usr/openv/netbackup/logs/bprd/root.<mmddyy>_<nnnnn>.log
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661397-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14675155-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vxlogview` returns no entries | Check the originator ID in the Logging Reference Guide (for example 116 = nbpem, 117 = nbjm, 118 = nbrb, 111 = nbemm); `-i` only works for services. |
    | `tail: cannot open ... No such file or directory` | Legacy log directories exist only if created (`mklogdir`, or `mkdir /usr/openv/netbackup/logs/bprd`); list the directory to find the current `<user>.<mmddyy>_<nnnnn>.log` file. |
---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Netbackup — Procedures](../procedures/)
- [Netbackup — Scripts](../scripts/)
- [Netbackup — Health Checks](../health-checks/)
