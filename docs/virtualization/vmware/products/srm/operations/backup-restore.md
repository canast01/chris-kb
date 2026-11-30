---
tags:
  - operations
  - srm
  - vmware
description: "Backup and Restore reference covering Backup Schedule Recommendation, SRM Configuration Export (Migration / Documentation), vSphere Replication Appliance..."
---
# SRM — Backup and Restore

<div class="kb-summary">
Backup and Restore reference covering Backup Schedule Recommendation, SRM Configuration Export (Migration / Documentation), vSphere Replication Appliance Backup, Recovery Plan PDF Export, SRM Database Considerations and 2 more sections.

*Applies to: SRM 8.x / 9.x*
</div>
![SRM — Backup and Restore](../../../../../assets/virtualization-vmware-srm-operations-backup-restore.svg)

  SRM Backup Sources

## SRM Configuration Export

Broadcom says the 9.1 export includes **protection groups, recovery plans**, inventory
mappings, placeholder datastores, advanced settings and array managers.

1. Check the site pair is working, with SRM running at **both sites**.
2. Open the site pair's **Summary**, then choose **Export/Import Protection and Recovery
   Configuration → Export → Download**.
3. Store the file securely, away from both SRM servers. Export again after each change.

These are the 9.1 menu names. See [Broadcom's guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/overview/exporting-and-importing-site-recovery-manager-configuration-data.html).

---

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## vSphere Replication Appliance Backup

### Snapshot-Based Backup

```bash
# Take a snapshot of the VR appliance via govc (do during low-change-rate window)
govc snapshot.create -vm "vr-appliance-01" \
  "VR-Backup-$(date +%Y%m%d)" \
  -d "Scheduled VR appliance backup"

# List existing snapshots
govc snapshot.tree -vm "vr-appliance-01"

# Remove old snapshots (keep only last 2)
govc snapshot.remove -vm "vr-appliance-01" "VR-Backup-20260401"
```


```text title="Expected output"
Created snapshot VR-Backup-20250117 on vr-appliance-01
Snapshot created successfully with ID: snapshot-42

snapshot-42
  VR-Backup-20250117 (2025-01-17T14:32:18Z)
    VR-Backup-20250110 (2025-01-10T09:15:42Z)
      VR-Backup-20250103 (2025-01-03T11:47:09Z)

Snapshot VR-Backup-20260401 removed successfully
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `govc: object 'vr-appliance-01' not found` | Verify the VM name matches exactly in vCenter inventory and set GOVC_URL, GOVC_USERNAME, GOVC_PASSWORD environment variables. |
    | `Error: snapshot 'VR-Backup-20260401' not found` | List snapshots with `govc snapshot.tree -vm "vr-appliance-01"` to confirm the snapshot name exists before removal. |
**Note:** Do not leave snapshots on the VR Appliance indefinitely. The VR Appliance receives replication data continuously — snapshot growth can fill the datastore.

### OVF Export (for cold backups or migration)

```bash
# Power off the VR Appliance (during maintenance window)
govc vm.power -off vr-appliance-01

# Export to OVF
govc export.ovf \
  -vm "vr-appliance-01" \
  -o /backup/vrm/vr-appliance-01-$(date +%Y%m%d).ovf

# Power on
govc vm.power -on vr-appliance-01
```


```text title="Expected output"
Powering off VM: vr-appliance-01
VM powered off successfully.
Exporting VM vr-appliance-01 to OVF format...
Export completed: /backup/vrm/vr-appliance-01-20240315.ovf
OVF export size: 4.2 GB
Powering on VM: vr-appliance-01
VM powered on successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `govc: error: vm "vr-appliance-01" not found` | Verify the VM name matches exactly in vCenter and confirm vSphere credentials are set via `govc login`. |
    | `mkdir: cannot create directory '/backup/vrm': Permission denied` | Ensure the backup directory exists and the user running govc has write permissions, or create it with `sudo mkdir -p /backup/vrm && sudo chmod 755 /backup/vrm`. |
    | `Error exporting VM: insufficient disk space` | Verify the target filesystem has at least 5 GB free space using `df -h /backup/vrm` before exporting. |
### VR VAMI Config Backup

The VAMI provides a configuration export that captures network settings, registration info, and certificates:

```text
https://<vr-appliance>:5480 → Administration → Backup
```

Download the backup tar file and store with the OVF export.

---

## Recovery Plan PDF Export

SRM can generate a PDF summary of a Recovery Plan from the UI. This is useful for:
- Change management documentation.
- Audit evidence.
- Offline reference during a DR event when vCenter may be unavailable.

Export path: SRM UI → Recovery Plan → **Export** → Export as PDF

Contents include:
- All steps in priority group order.
- Per-VM IP customization rules.
- Pre/post power-on commands.
- Network and resource mappings applied.

Export after every change to a Recovery Plan and store in your documentation system or DR runbook.

---

## SRM Database Considerations

### Embedded Database (Default)

SRM Server (Windows, pre-8.x) uses an embedded SQL Server Express database by default.

- Max size: 4 GB (SQL Express limit).
- Suitable for: ≤ 250 protected VMs.
- Location: `C:\Program Files\VMware\VMware vCenter Site Recovery Manager\db\`

Backup:

```powershell
# Backup SRM embedded database (Windows)
$backupPath = "C:\SRMBackup\srm-db-$(Get-Date -Format yyyyMMdd).bak"
Invoke-Sqlcmd -Query "BACKUP DATABASE [VMware DR] TO DISK = '$backupPath'" `
  -ServerInstance "localhost\VIMSERVICESRM"
```

### External Database (Enterprise deployments)

For > 250 VMs, use an external SQL Server or Oracle database. Configure during SRM Server installation.

Backup is handled by your standard SQL Server backup policy — include the SRM database (`VMware DR`) in your backup jobs.

### SRM Appliance (8.x+)

The SRM appliance uses an embedded vPostgres database. Don't rely on a vCenter backup to restore recovery plans or protection groups. Export the configuration. The appliance has no separate DB backup procedure — use snapshot + vCenter VCSA backup.

---

## Protection Group Inventory Backup

Keep a separate record of protected VMs and their configuration for use during recovery when vCenter may be unavailable.

```powershell
# PowerCLI: Export all Protection Groups and their protected VMs
Import-Module VMware.VimAutomation.Srm

Connect-VIServer -Server vcenter-protected.example.com
$srm = Connect-SrmServer -SrmServerAddress srm-protected.example.com

$srmApi = $srm.ExtensionData

$output = @()
$pgs = $srmApi.Protection.ListProtectionGroups()
foreach ($pgRef in $pgs) {
    $pg = $pgRef.GetInfo()
    $vms = $pgRef.ListProtectedVms()
    foreach ($vm in $vms) {
        $output += [PSCustomObject]@{
            ProtectionGroup = $pg.Name
            VMName          = $vm.Vm.MoRef.Value
            State           = $vm.State
            PeerState       = $vm.PeerState
        }
    }
}

$output | Export-Csv -Path "C:\Backup\srm-protection-groups-$(Get-Date -Format yyyyMMdd).csv" -NoTypeInformation
Write-Host "Exported $($output.Count) protected VM entries"
```

---

## Restore SRM After vCenter Restore

!!! danger "Don't assume your plans will come back on their own"
    The old claim that restoring vCenter or registering a new appliance brings back
    protection groups and recovery plans **wasn't verified**. Don't remove an appliance or
    its vCenter registration based on it.

Contact Broadcom Support before you rebuild or re-pair SRM. Keep your latest export safe.
To import it, Broadcom's 9.1 guide says:

- You need a **clean SRM installation**. Connect it to the same vCenter, or one with the
  **same inventory**
- If you use vSphere Replication, **import its configuration first**
- If the export includes array managers, have their login details ready

See [Broadcom's import requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/overview/exporting-and-importing-site-recovery-manager-configuration-data.html). Before you test a plan, follow the
[safe test steps](procedures.md#safe-recovery-test).

---

## See also

- [SRM — Procedures](../procedures/)
- [VMware SRM — Common Issues](../../troubleshooting/common-issues/)
- [SRM — Health Checks](../health-checks/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
