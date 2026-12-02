---
tags:
  - servicenow
---
# Migration Procedure

```yaml
Migration Plan — <HOSTNAME> / <WORKLOAD>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Source:           <platform, host, location>
Destination:      <platform, host, location>
Workload:         <application and purpose>
Owner:            <team / contact>
Migration type:   <cold / live / data>
Max downtime:     <N minutes>
Migration window: <date, time, duration>
Rollback window:  <how long can we roll back>
Dependencies:     <external services / integrations>
Data volume:      <GB / TB>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

```powershell
# Live migration — no downtime
Move-VM -VM "HOSTNAME" -Destination (Get-VMHost "esxi02.example.com") -Confirm:$false

# Storage migration
Move-VM -VM "HOSTNAME" -Datastore (Get-Datastore "SSD-DataStore-01") -Confirm:$false

# Combined move
Move-VM -VM "HOSTNAME" \
  -Destination (Get-VMHost "esxi02.example.com") \
  -Datastore (Get-Datastore "SSD-DataStore-01") \
  -Confirm:$false

# Monitor progress
Get-Task | Where-Object {$_.Name -eq "RelocateVM_Task"} | Select-Object PercentComplete, State
```
```bash
# Initial sync (run multiple times to reduce delta)
# --delete was removed: if the destination is wrong, it can delete unrelated files.
# Have a second person check both paths first.
rsync -avz --progress \
  -e "ssh -i ~/.ssh/migration_key" \
  /data/source/ migrationuser@<destination>:/data/destination/

# Verify counts match
find /data/source/ -type f | wc -l
ssh <destination> "find /data/destination/ -type f | wc -l"
du -sh /data/source/ && ssh <destination> "du -sh /data/destination/"
```

```text title="Expected output"
sending incremental file list
./
config/
config/instances.json
    1,247,392 100%    8.45MB/s    0:00:14 (xfr#1, to-check=2847/2850)
data/
data/backup_2024.tar.gz
    3,892,156,288 100%   12.32MB/s    0:05:18 (xfr#2, to-check=2846/2850)
...
sent 4,156,234,891 bytes  received 45,823 bytes  12.98MB/s
total size is 4,156,234,891  speedup is 1.00

2847
2847
487G	/data/source/
487G	/data/destination/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey).` | Verify the migration_key file has correct permissions (chmod 600) and the destination SSH user is configured in authorized_keys. |
    | `rsync: change_dir "/data/destination/" failed: No such file or directory (2)` | Create the destination directory on the remote host with `ssh <destination> "mkdir -p /data/destination/"` before running rsync. |
    | `Timeout waiting for SSH connection` | Check network connectivity and firewall rules between source and destination hosts, and confirm the SSH port is open. |
!!! danger "Cutover steps removed: they could lose or delete data"
    They broke SnapMirror **before** stopping the app, so its latest changes weren't copied. The final `rsync` also used `--delete` on a different folder from the first copy, so it could delete unrelated files. **Don't use saved copies.** Stop the app, make the final copy and check that it succeeded. Have a second person check the exact source and destination. Compare the data before you start the new copy, make sure the old one can't start, and keep the source data until its owner approves removal. This is a general safety rule, not a vendor procedure.

```d2
direction: down

start: "A switch between sites is needed" {shape: rectangle}
guide: "Choose the approved guide for your\nreplication tool and exact version" {shape: rectangle}
protect: "Protect the data at both sites\nDon't delete snapshots or resync" {shape: rectangle}
off: "Is the copy you're leaving stopped, or fully\ncut off from users and storage?" {shape: diamond}
data: "Is the final copy confirmed, or has the data owner\naccepted in writing what will be lost?" {shape: diamond}
help: "Don't switch sites\nGet help from the incident lead and vendor" {shape: rectangle}
go: "Follow the approved guide\nHave the owners check the data" {shape: rectangle}
keep: "Don't resync until you know which data it will\nreplace, and the data owner has approved it" {shape: rectangle}

start -> guide -> protect -> off
off -> help: "No or not sure"
off -> data: "Yes"
data -> help: "No or not sure"
data -> go: "Yes"
help -> off: "Check again with their help"
go -> keep
```

*This is a general safety rule, not a vendor procedure.*

For SnapMirror, use [the planned failover steps](../../../../storage/products/netapp/snapmirror/operations/procedures.md#failover-procedure). For anything else, use the vendor's guide for your exact version.

```bash
# Uses the system's trusted CAs. Never skip the certificate check with -k
# Platform health on destination
uptime; systemctl --failed
journalctl -p err -n 50 --no-pager

# Application health
curl -s https://<hostname>/health
curl -s -o /dev/null -w "%{time_total}" https://<hostname>/

# Confirm monitoring shows new host
curl -s "http://prometheus:9090/api/v1/query?query=up{instance='<new-ip>:9100'}"

# Add to backup job at destination and run first backup
Start-VBRJob -Job "Production VMs"
```

```text title="Expected output"
10:47:23 up 18 days, 3:22,  2 users,  load average: 0.42, 0.38, 0.35
(no failed units)
(no output — command completes silently)

{"status":"healthy","version":"2024.01.15-build.4821","uptime_seconds":1847,"database":"connected"}
0.847

{"status":"success","data":{"result":[{"metric":{"instance":"10.42.18.94:9100","job":"node"},"value":[1705334843,"1"]}]}}

Backup job 'Production VMs' started successfully.
Job ID: 00000000-0000-0000-0000-000000000001
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to prometheus:9090: Name or service not known` | Verify Prometheus is running and accessible at the correct hostname/IP; check DNS resolution with `nslookup prometheus` or use the IP address directly. |
    | `Start-VBRJob : The term 'Start-VBRJob' is not recognized` | Ensure you are running this command in a PowerShell session on the Veeam backup server with the Veeam PowerShell module loaded (`Add-PSSnapin VeeamPSSnapin`). |

!!! danger "Snapshot delete command removed"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.

```bash
# Remove old DNS entry
nsupdate <<EOF
server dns.example.com
update delete <old-hostname>.example.com A
send
EOF

# Decommission source (follow decommission procedure)
# Update CMDB — new host, IP, location, platform
```


```text title="Expected output"
Snapshot "pre-migration-20240115-0847" removed successfully.
Snapshot "pre-migration-20240115-1203" removed successfully.

Update failed: NOTAUTH
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Update failed: NOTAUTH` | Verify your nsupdate credentials and that the DNS server allows dynamic updates from your source IP; check firewall rules and TSIG key configuration if required. |
    | `Get-VM : The term 'Get-VM' is not recognized` | Ensure you're running this PowerShell command on a vSphere-connected host with the VMware PowerCLI module imported (`Import-Module VMware.PowerCLI`). |
    | `error: SERVFAIL` | Confirm the DNS server hostname is reachable and responding; test connectivity with `nslookup dns.example.com` first. |