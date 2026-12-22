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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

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
