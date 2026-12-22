---
tags:
  - servicenow
description: "Safely removes a server, VM, or cloud instance from production — preventing orphaned monitoring alerts, failed backup jobs, billing waste, and security..."
---
# System Decommission Procedure

<div class="kb-summary">
Safely removes a server, VM, or cloud instance from production — preventing orphaned monitoring alerts, failed backup jobs, billing waste, and security exposure from unmanaged systems.

*Applies to: ServiceNow*
</div>

## Decommission Workflow

```d2
direction: right

A: "Decommission\nrequest raised" {shape: rectangle}
B: "Owner approval\nand data sign-off" {shape: rectangle}
C: "Dependency check\nand notification" {shape: rectangle}
D: "Data retention\nreview" {shape: rectangle}
E: "Remove from\nmonitoring + backup" {shape: rectangle}
F: "Revoke access\nand credentials" {shape: rectangle}
G: "Shut down\nand archive" {shape: rectangle}
H: "Reclaim resources\nor delete VM" {shape: rectangle}
I: "CMDB and\ndocumentation update" {shape: rectangle}

A -> B
B -> C
C -> D
D -> E
E -> F
F -> G
G -> H
H -> I
```

| Data Category | Decision | Signed Off |
|---|---|---|
| Application data | Archive / Delete | ☐ |
| Log files | Archive / Delete | ☐ |
| Database data | Archive / Migrate | ☐ |
| SSL certificates | Revoke | ☐ |
| SSH keys | Rotate on dependents | ☐ |

## 4. Remove from Monitoring

```bash
# Prometheus — remove from scrape targets
# Edit prometheus/targets/linux_hosts.yml — delete host entry

# Verify no active alerts for this host
curl -s "http://prometheus:9090/api/v1/alerts" | \
  python3 -c "import sys,json; [print(a) for a in json.load(sys.stdin)['data']['alerts'] if '<hostname>' in str(a)]"

# Zabbix — disable host via API
curl -s -X POST http://zabbix.example.com/api_jsonrpc.php \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"host.update","params":{"hostid":"<id>","status":1},"auth":"<token>","id":1}'
```

## 5. Remove from Backup

```bash
# Veeam — remove from backup job
$job = Get-VBRJob -Name "Production VMs"
$vm = Get-VBRJobObject -Job $job | Where-Object Name -eq "<hostname>"
Remove-VBRJobObject -Job $job -Objects $vm

# Delete backup data (only after retention period confirmed)
# Veeam UI: Home → Backups → Disk → <hostname> → Delete from Disk

# Commvault — retire client
# CommCell Console: Client Computers → <hostname> → Retire Client
```

## 6. Revoke Access and Credentials

```bash
# Remove SSH authorized keys
ssh root@<hostname> "rm -f /home/ansible/.ssh/authorized_keys"

# CyberArk — remove managed account
# CyberArk UI: Accounts → search <hostname> → Delete

# Venafi — revoke SSL certificate
# Venafi TLS Protect: Certificates → <hostname> → Revoke and Delete

# Active Directory — disable computer account (disable first, delete after 30 days)
Disable-ADComputer -Identity "<HOSTNAME>" -Confirm:$false

# Remove DNS records
nsupdate <<EOF
server dns.example.com
update delete <hostname>.example.com A
update delete <reverse-ip>.in-addr.arpa. PTR
send
EOF

# Verify removal
nslookup <hostname>.example.com
```

## 7. Shutdown and Delete

### Virtual Machine

!!! danger "Delete commands removed: deleting a VM can't be undone"
    They deleted the VM and its disks without asking for confirmation. Before anyone deletes a VM, check its exact name and ID with a second person. Make sure the backup has been test-restored, nothing else uses its disks, no legal hold applies, and the data owner has approved it in writing. This is a general safety rule, not a vendor procedure.

### Physical Server

```bash
shutdown -h now
# DRAC: racadm serveraction powerdown
# iLO:  ilorest set PowerState=Off

# After physical removal:
# → Coordinate rack removal with data centre team
# → Complete hardware disposal form (WEEE compliance)
# → Update asset management with disposal method
```

### Cloud Instance

!!! danger "Delete commands removed: they could delete live systems and data"
    Some skipped the confirmation, and deleting a cloud instance can delete its disks too. Before anyone deletes one, check its exact ID, account and region or zone with a second person. Make sure its data is backed up and test-restored, no legal hold applies, and the data owner has approved it in writing. This is a general safety rule, not a vendor procedure.

## 8. CMDB and Ansible Cleanup

```bash
# Ansible — remove from inventory
git rm -r inventory/production/host_vars/<hostname>.example.com/
# Remove host entry from hosts.yml
git commit -m "Decommission <hostname> — CHG-XXXX"
git push

# CMDB entry: Status → Retired, Decommission date → YYYY-MM-DD
```

## Decommission Checklist

| Step | Done |
|---|---|
| Owner sign-off obtained | ☐ |
| Change ticket approved | ☐ |
| All dependents notified | ☐ |
| Data retention review complete | ☐ |
| Archive transferred (if required) | ☐ |
| Removed from monitoring | ☐ |
| Removed from backup jobs | ☐ |
| SSH keys removed | ☐ |
| PAM accounts removed | ☐ |
| SSL certificates revoked | ☐ |
| AD computer account disabled | ☐ |
| DNS records removed | ☐ |
| Powered off | ☐ |
| VM deleted / hardware reclaimed | ☐ |
| CMDB status set to Retired | ☐ |
| Ansible inventory updated | ☐ |
| Change ticket closed | ☐ |
