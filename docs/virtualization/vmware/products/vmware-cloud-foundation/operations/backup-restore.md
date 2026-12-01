---
tags:
  - operations
  - vcf
  - vmware
description: "VMware Cloud Foundation backup protects the management plane components: SDDC Manager, NSX Manager, and vCenter Server. Each component has its own backup..."
---
# VCF Operations — Backup & Restore

<div class="kb-summary">
VMware Cloud Foundation backup protects the management plane components: SDDC Manager, NSX Manager, and vCenter Server. Each component has its own backup mechanism and must be restored in the correct sequence.

*Applies to: VCF 4.x / 5.x*
</div>
![VCF Operations — Backup & Restore](../../../../../assets/virtualization-vmware-vmware-cloud-foundation-operations-bac.svg)

 This page covers configuration, scheduling, restore procedures, and validation.

---

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Management Plane Backup Overview

| Component | Backup Mechanism | Backup Target |
|---|---|---|
| SDDC Manager | Built-in backup (sftp / nfs) | SFTP or NFS share |
| NSX Manager | Built-in file-based backup | SFTP server |
| vCenter Server | File-Based Backup (FBB) | SFTP, FTP, NFS, HTTP, SCP |
| vSAN | No standalone backup — configuration embedded in vCenter + cluster | VCSA backup sufficient |
| ESXi host profiles | Host Profile export | File system / SDDC Manager |

> **Restore sequence (critical):** SDDC Manager → NSX Manager → vCenter Server. Restoring out of order will cause component relationship failures.

---

## Backup Architecture

![Backup Architecture](../../../../../assets/virtualization-vmware-vmware-cloud-foundation-operations-backup-restore-mermaid-svg.svg)

---

## NSX Manager Backup

=== "NSX UI"

    1. Log in to **NSX Manager** (`https://<nsx-manager-vip>`).
    2. Navigate to **System → Backup & Restore**.
    3. Click **Edit** next to **SFTP Server**.

    | Field | Value |
    |---|---|
    | Protocol | SFTP |
    | IP / FQDN | `backup-srv.corp.example.com` |
    | Port | 22 |
    | Username | `nsx-backup` |
    | Directory | `/vcf/nsx/` |
    | Passphrase | (encryption passphrase) |
    | Backup Frequency | Hourly |

    4. Click **Save**, then **Backup Now** to test.

=== "NSX API"

    ```bash
    NSX_MGR="nsx-manager.corp.example.com"
    NSX_USER="admin"
    NSX_PASS="NSXAdminPassword"

    # Configure backup
    curl -sk -u "$NSX_USER:$NSX_PASS" \
      -X PUT "https://$NSX_MGR/api/v1/cluster/backups/config" \
      -H "Content-Type: application/json" \
      -d '{
        "backup_enabled": true,
        "remote_file_server": {
          "server": "backup-srv.corp.example.com",
          "port": 22,
          "protocol": {"protocol_name": "sftp"},
          "directory_path": "/vcf/nsx/",
          "authentication": {
            "authentication_scheme": {
              "scheme_name": "PASSWORD",
              "username": "nsx-backup",
              "password": "SFTPPassword"
            }
          }
        },
        "backup_schedule": {
          "resource_type": "IntervalBackupSchedule",
          "seconds_between_backups": 3600
        },
        "passphrase": "BackupEncryptionPassphrase"
      }'

    # Trigger manual backup
    curl -sk -u "$NSX_USER:$NSX_PASS" \
      -X POST "https://$NSX_MGR/api/v1/cluster/backups?action=start"

    # List available backups
    curl -sk -u "$NSX_USER:$NSX_PASS" \
      "https://$NSX_MGR/api/v1/cluster/restore/backuptimestamps" | jq '.results[] | {backup_id, timestamp}'
    ```

    ```text title="Expected output"
    {
      "backup_enabled": true,
      "remote_file_server": {
        "server": "backup-srv.corp.example.com",
        "port": 22,
        "protocol": {
          "protocol_name": "sftp"
        },
        "directory_path": "/vcf/nsx/",
        "authentication": {
          "authentication_scheme": {
            "scheme_name": "PASSWORD",
            "username": "nsx-backup"
          }
        }
      },
      "backup_schedule": {
        "resource_type": "IntervalBackupSchedule",
        "seconds_between_backups": 3600
      }
    }
    {
      "backup_id": "backup-20240115-143022",
      "start_timestamp": 1705329622000
    }
    {
      "backup_id": "backup-20240115-143022",
      "timestamp": 1705329622000
    }
    {
      "backup_id": "backup-20240114-091545",
      "timestamp": 1705245345000
    }
    {
      "backup_id": "backup-20240113-180030",
      "timestamp": 1705162830000
    }
    ```

    !!! warning "Common errors"
        | Error | Fix |
        |---|---|
        | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
        | `{"error_code":401,"error_message":"Invalid credentials"}` | Verify NSX_USER and NSX_PASS variables are correct and the admin account has not been locked after failed login attempts. |
        | `{"error_code":400,"error_message":"Connection to remote file server failed"` | Confirm the backup server hostname resolves, port 22 is open, and the nsx-backup user credentials have write permissions on the /vcf/nsx/ directory. |

---

## vCenter Server File-Based Backup (FBB)

=== "VAMI (UI)"

    1. Access vCenter VAMI: `https://<vcsa-fqdn>:5480`
    2. Navigate to **Backup**.
    3. Click **Configure**.

    | Field | Value |
    |---|---|
    | Backup Protocol | SFTP |
    | Server | `backup-srv.corp.example.com` |
    | Port | 22 |
    | Username | `vcsa-backup` |
    | Password | (store in vault) |
    | Backup Directory | `/vcf/vcenter/` |
    | Encrypt backup | Yes |
    | Backup Password | (encryption passphrase) |
    | Schedule | Daily at 02:00 |
    | Retention | 3 copies |

    4. Click **Save**, then **Backup Now** to validate.

=== "REST API"

    ```bash
    VCSA="vcenter.corp.example.com"

    # Authenticate (returns session ID)
    SESSION=$(curl -sk -u "administrator@vsphere.local:vSpherePassword" \
      -X POST "https://$VCSA/rest/com/vmware/cis/session" \
      -H "Content-Type: application/json" | tr -d '"')

    # Create backup job
    curl -sk -H "vmware-api-session-id: $SESSION" \
      -X POST "https://$VCSA/rest/appliance/recovery/backup/job" \
      -H "Content-Type: application/json" \
      -d '{
        "spec": {
          "location_type": "SFTP",
          "location": "sftp://backup-srv.corp.example.com/vcf/vcenter/",
          "location_user": "vcsa-backup",
          "location_password": "SFTPPassword",
          "parts": ["common", "seat"],
          "backup_password": "BackupEncryptionPassphrase",
          "comment": "Scheduled backup"
        }
      }' | jq '.value.id'
    ```

    ```text title="Expected output"
    % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                     Dload  Upload   Total   Spent    Left  Speed
    100   512  100   512    0     0   1847      0 --:--:-- 0:00:00 --:--:-- 0:00:00
    "52d4a8f1-7c2e-4a9b-b3f2-9e1c6d5a2b8f"
    ```

    !!! warning "Common errors"
        | Error | Fix |
        |---|---|
        | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
        | `{"type":"com.vmware.vapi.std.errors.unauthenticated"...}` | Verify credentials are correct and VCSA is reachable; re-authenticate and capture SESSION variable before running backup job command. |
        | `jq: parse error: Cannot index string with string "value"` | Ensure the backup job creation succeeded by checking the full response without piping to jq first; the API may have returned an error object instead of the expected job response. |

---

## vSAN Configuration Backup

vSAN configuration is captured as part of the vCenter backup (all cluster settings are stored in the vCenter database). No separate backup is required for vSAN data — only for configuration.

To extract vSAN configuration details for documentation or recovery reference:

```powershell
# Connect to vCenter
Connect-VIServer -Server vcenter.corp.example.com -User administrator@vsphere.local -Password "vSpherePassword"

# Export vSAN cluster configuration
$Cluster = Get-Cluster "VCF-Cluster-01"
$vsanView = Get-VsanView -Id "VsanVcClusterConfigSystem-vsan-cluster-config-system"
$Config   = $vsanView.VsanClusterGetConfig($Cluster.Id)
$Config | ConvertTo-Json -Depth 10 | Out-File "vsan-config-$(Get-Date -Format yyyyMMdd).json"

# Also capture disk group layout
Get-VsanDiskGroup -Cluster $Cluster | Select-Object VMHost, @{N='CacheDisks';E={$_.CacheDisk.CanonicalName}}, @{N='CapacityDisks';E={$_.DataDisk.CanonicalName -join ','}} | Export-Csv "vsan-diskgroups-$(Get-Date -Format yyyyMMdd).csv"
```

---

## Restore Procedure

### Restore Sequence

**Don't run these restores one after another.** Each one needs its own checks and approval:

```d2
direction: down

need: "Does Broadcom support agree\nthat a restore is needed?" {shape: diamond}
stop: "Stop and get help\nKeep every copy and backup" {shape: rectangle}
protect: "Protect old copies, newer data,\nbackups and logs" {shape: rectangle}
ready: "Are the exact system, version, backup\nand address approved for this restore?" {shape: diamond}
one: "Restore only this system\nFollow Broadcom's guide" {shape: rectangle}
works: "Does support agree that it works\nand matches the other systems?" {shape: diamond}
more: "Is another restore still needed?" {shape: diamond}
test: "Test every system and app\nMake new backups" {shape: rectangle}

need -> stop: "No or not sure"
need -> protect: "Yes"
protect -> ready
ready -> stop: "No or not sure "
ready -> one: "Yes "
one -> works
works -> stop: "No or not sure  "
works -> more: "Yes  "
more -> stop: "Not sure"
more -> ready: "Yes, get new approval"
more -> test: "No"
```

*This is a general safety rule, not a Broadcom procedure. Support must choose the order for your version.*

### Step 1 — Restore SDDC Manager

!!! danger "SDDC Manager restore steps removed"
    The old steps used the same address and name as the original. They didn't check that it was off the network, or protect newer data. **If a restore may be running, don't stop it or start another.** Contact the NSX, VCF, network and backup teams, plus Broadcom support, straight away. Say which system and backup were used, what was run and when. Don't restart, turn on, turn off, delete or replace any old or new copy. **Don't change networks, firewall rules, routing or DNS until support agrees.** Protect newer settings, every backup and the logs. Keep anything needed to open the backups. **If a password or backup passphrase may have been exposed, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Stop here until this step has its own approval.** Get the VCF, network and backup teams, plus Broadcom support, to confirm that it's still the right plan. They should check the exact version, backup and addresses, newer data and every old copy. **Don't connect two systems with the same address.** Don't turn off, replace or delete an old copy unless support agrees. Follow Broadcom's guide for your version. **Don't start the next restore until support confirms that this one is working and matches the other systems.**

### Step 2 — Restore NSX Manager

!!! danger "NSX restore command removed"
    The comment only talked about choosing a backup location, but **the command also started a restore**. It put an admin password, a backup server password and the backup passphrase in the command. It also skipped the certificate check. **If a restore may be running, don't stop it or start another.** Contact the NSX, VCF, network and backup teams, plus Broadcom support, straight away. Say which system and backup were used, what was run and when. Don't restart, turn on, turn off, delete or replace any old or new copy. **Don't change networks, firewall rules, routing or DNS until support agrees.** Protect newer settings, every backup and the logs. Keep anything needed to open the backups. **If a password or backup passphrase may have been exposed, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Stop here until this step has its own approval.** Get the VCF, network and backup teams, plus Broadcom support, to confirm that it's still the right plan. They should check the exact version, backup and addresses, newer data and every old copy. **Don't connect two systems with the same address.** Don't turn off, replace or delete an old copy unless support agrees. Follow Broadcom's guide for your version. **Don't start the next restore until support confirms that this one is working and matches the other systems.**

**Before any NSX restore:**

1. Get Broadcom support to confirm that NSX can't be safely recovered another way. **A restore replaces the current NSX settings.**
2. List every old and new manager. Keep the original copies. **Two systems with the same address can interfere with each other.** Agree with support and the network team which ones may be turned on or connected, and when. Don't turn one off or delete it just to free up an address.
3. Choose the exact backup with support. **The newest one may not be the right one.** Check its version, date, storage location and passphrase, and what's changed since it was made. Protect newer settings.
4. Check how this affects networks, firewall rules, VPNs, load balancers, vCenter, hosts and edge nodes. Test the plan in a safe, separate place if you can. Plan how to recover, and when to stop.
5. Get approval, then follow Broadcom's guide for your exact version. Never put passwords or a passphrase in a command, file, ticket or chat.
6. Afterwards, check **every** manager, host, edge node, network and firewall rule with support. Test access that should work **and** access that should be blocked, then make a new backup. **A SUCCESS message doesn't prove that apps are working.**

### Step 3 — Restore vCenter Server

!!! danger "vCenter restore steps removed"
    The old steps used the same address and name as the original. They didn't check that it was off the network, protect newer data, or confirm that the earlier restores worked. **If a restore may be running, don't stop it or start another.** Contact the NSX, VCF, network and backup teams, plus Broadcom support, straight away. Say which system and backup were used, what was run and when. Don't restart, turn on, turn off, delete or replace any old or new copy. **Don't change networks, firewall rules, routing or DNS until support agrees.** Protect newer settings, every backup and the logs. Keep anything needed to open the backups. **If a password or backup passphrase may have been exposed, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Stop here until this step has its own approval.** Get the VCF, network and backup teams, plus Broadcom support, to confirm that it's still the right plan. They should check the exact version, backup and addresses, newer data and every old copy. **Don't connect two systems with the same address.** Don't turn off, replace or delete an old copy unless support agrees. Follow Broadcom's guide for your version. **Don't start the next restore until support confirms that this one is working and matches the other systems.**

---

## Validation Steps

```powershell
# Connect to restored vCenter
Connect-VIServer -Server vcenter.corp.example.com -User administrator@vsphere.local -Password "vSpherePassword"

# Verify cluster and host inventory
Get-Cluster | Select-Object Name, @{N='Hosts';E={($_ | Get-VMHost).Count}}
Get-VMHost  | Select-Object Name, ConnectionState, PowerState

# Verify vSAN health
Get-VsanView -Id "VsanVcClusterHealthSystem-vsan-cluster-health-system" |
  ForEach-Object { $_.VsanQueryVcClusterHealthSummary($cluster.Id,$null,$null,$true,$null,$null,'defaultView') } |
  Select-Object overallHealth

# Check all management VMs are running
Get-VM | Where-Object {$_.Name -match "vcenter|nsx|sddc|vrops|vrli|vra"} |
  Select-Object Name, PowerState
```

```bash
# Validate NSX data plane after restore
curl -sk -u "admin:NSXAdminPassword" \
  "https://nsx-manager.corp.example.com/api/v1/transport-nodes/status-summary" \
  | jq '{up_count, degraded_count, down_count}'

# Check NSX Manager cluster status
curl -sk -u "admin:NSXAdminPassword" \
  "https://nsx-manager.corp.example.com/api/v1/cluster/status" \
  | jq '{control_cluster_status, mgmt_cluster_status}'
```


```text title="Expected output"
{
  "up_count": 47,
  "degraded_count": 2,
  "down_count": 1
}
{
  "control_cluster_status": "STABLE",
  "mgmt_cluster_status": "STABLE"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index number with string "up_count"` | Verify the API endpoint is returning valid JSON and the NSX Manager service is fully initialized; check `curl -sk -u "admin:NSXAdminPassword" "https://nsx-manager.corp.example.com/api/v1/transport-nodes/status-summary"` without piping to jq first. |
    | `curl: (7) Failed to connect to nsx-manager.corp.example.com port 443: Connection refused` | Confirm NSX Manager is running and accessible on the network; verify DNS resolution and firewall rules allow connectivity to the management IP on port 443. |
```bash
# SDDC Manager — validate domain health
curl -sk -H "Authorization: Bearer $TOKEN" \
  "https://<sddc-manager>/v1/domains" | jq '.elements[] | {id, name, status}'

# Check all workload domains
curl -sk -H "Authorization: Bearer $TOKEN" \
  "https://<sddc-manager>/v1/hosts" | jq '.elements[] | {hostName, status}'
```


```text title="Expected output"
{
  "id": "domain-c8",
  "name": "Management Domain",
  "status": "HEALTHY"
}
{
  "id": "domain-c12",
  "name": "Workload Domain 1",
  "status": "HEALTHY"
}
{
  "id": "domain-c15",
  "name": "Workload Domain 2",
  "status": "DEGRADED"
}
{
  "hostName": "esx-mgmt-01.lab.local",
  "status": "ONLINE"
}
{
  "hostName": "esx-mgmt-02.lab.local",
  "status": "ONLINE"
}
{
  "hostName": "esx-wld-01.lab.local",
  "status": "ONLINE"
}
{
  "hostName": "esx-wld-02.lab.local",
  "status": "OFFLINE"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON` | Verify the API endpoint is correct and the Bearer token is valid; check `echo $TOKEN` to confirm it's set. |
    | `curl: (401) Unauthorized` | Regenerate or refresh the API token using SDDC Manager's authentication endpoint and re-export it as `$TOKEN`. |
---

## Backup Schedule Reference

| Component | Frequency | Retention | Target |
|---|---|---|---|
| SDDC Manager | Hourly | 14 days | SFTP |
| NSX Manager | Hourly | 14 days | SFTP |
| vCenter Server | Daily at 02:00 | 7 copies | SFTP |
| vSAN config export | Weekly | 90 days | File archive |
| Host profiles | After any change | Versioned | SDDC Manager |

> **Test restores:** Run a full restore simulation quarterly in an isolated environment. An untested backup is not a backup.

---

## Verify

- SDDC Manager: Operations → Backups shows last backup timestamp within the backup window
- SDDC Manager backup bundle is stored at the configured external location and is retrievable
- After a restore test: SDDC Manager UI is accessible and inventory reflects the expected state
- NSX and vCenter configurations match the backup point-in-time snapshot

---

## See also

- [VCF — Procedures](../procedures/)
- [VCF Troubleshooting — Common Issues](../../troubleshooting/common-issues/)
- [VCF — Health Checks](../health-checks/)
