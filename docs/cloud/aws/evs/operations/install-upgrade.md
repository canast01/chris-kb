---
tags:
  - aws
  - operations
description: "VCF upgrades via SDDC Manager, ESXi patching lifecycle, NSX-T and HCX upgrade sequence, pre-upgrade checklist, rollback considerations, and EVS host AMI..."
---
# Amazon EVS — Lifecycle & Upgrades

<div class="kb-summary">
VCF upgrades via SDDC Manager, ESXi patching lifecycle, NSX-T and HCX upgrade sequence, pre-upgrade checklist, rollback considerations, and the AWS-managed EC2 bare-metal host maintenance.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Lifecycle & Upgrades](../../../../assets/cloud-aws-evs-operations-install-upgrade.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## VCF Upgrade Order

The correct upgrade sequence for VCF on EVS is fixed and must not be changed. Each component must be upgraded before the component it manages — if vCenter is on a newer version than SDDC Manager supports, SDDC Manager cannot perform lifecycle operations. If ESXi is upgraded before NSX-T, the NSX-T host transport node may enter a degraded state.

```text
Required upgrade order:

1. SDDC Manager
   — controls all other component upgrades; must be current before proceeding
   — if SDDC Manager upgrade fails, do not proceed with any other component

2. vCenter Server
   — managed by SDDC Manager lifecycle workflows
   — vCenter must be compatible with the target NSX-T version before NSX-T upgrade

3. NSX-T Manager (3-node cluster)
   — upgraded before Edge nodes and host transport nodes
   — NSX-T upgrade is performed rolling: one manager node at a time

4. NSX-T Edge Nodes
   — upgraded after NSX Manager; before ESXi hosts
   — brief data plane interruption during each Edge node upgrade

5. ESXi Hosts (via vSphere Lifecycle Manager)
   — one host at a time; vSAN data evacuated before each host
   — managed via vLCM in vCenter, not SDDC Manager UI
   — ~30-60 min per host; allow time proportional to host count

6. HCX (if deployed)
   — upgrade last; you upgrade HCX on both sides (EVS does not)
   — keep the on-prem HCX Manager on a matching version
```

## Pre-Upgrade Checklist

Complete all of these before starting any VCF component upgrade.

**vSAN Health**

```powershell
$cluster = Get-Cluster -Name "EVS-Management-Cluster"
$vsanHealth = Get-VsanView -Id "VsanVcClusterHealthSystem-vsan-cluster-health-system"
$result = $vsanHealth.QueryVsanClusterHealthSummary($cluster.Id,$null,$null,$true,$null,$null,"defaultView")
$result.Groups | Where-Object { $_.GroupHealth -ne "green" } | Select GroupName, GroupHealth
```

All vSAN health groups must show `green` before proceeding. Any `yellow` or `red` group must be resolved first.

**vSAN Resync**

```powershell
Get-VsanResyncDashboard -Cluster (Get-Cluster "EVS-Management-Cluster") | Select BytesToSync, ActiveTasks
```

BytesToSync must be 0 before upgrading any host.

**NSX-T Stability**

```bash
NSX_URL="https://nsx-manager.vcf.internal"
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'NSX admin password: ' NSX_PASS; echo   # typed, not saved in shell history
curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$NSX_PASS") "$NSX_URL/api/v1/cluster/status" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('control_cluster_status',{}).get('status',''))"
```


```text title="Expected output"
STABLE
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to port 443: Connection refused` | Verify the NSX Manager is running and reachable at the IP/hostname in $NSX_URL, and that port 443 is not blocked by a firewall. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Check that $NSX_PASS is set correctly and the admin user has API permissions; an authentication failure returns HTML instead of JSON. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
Expected: `STABLE`. Do not upgrade if NSX-T is in `DEGRADED` or `UNSTABLE` state.

**No Active vMotion Operations**

```powershell
Get-Task | Where-Object { $_.Name -like "*vmotion*" -and $_.State -eq "Running" }
```

Wait for all vMotion tasks to complete before starting an upgrade.

**SDDC Manager Configuration Backup**

Take a manual backup of SDDC Manager configuration before upgrading:

```bash
SDDC_URL="https://sddc-manager.vcf.internal"
CA=/path/to/sddc-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'Password: ' PW; echo   # typed, not saved in shell history
TOKEN=$(printf '{"username":"administrator@vsphere.local","password":"%s"}' "$PW" |
  curl -s --cacert "$CA" -X POST "${SDDC_URL}/v1/tokens" -H "Content-Type: application/json" --data @- |
  python3 -c "import sys,json; print(json.load(sys.stdin).get('accessToken',''))")
unset PW
[ -n "$TOKEN" ] || echo "No token. Stop here: check the user name, password and certificate"

# Starts a backup to the backup server set up in SDDC Manager. Check that it finishes in SDDC Manager
curl -s --cacert "$CA" -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  "${SDDC_URL}/v1/backups/tasks" \
  -d '{"elements":[{"resourceType":"SDDC_MANAGER"}]}'
```


```text title="Expected output"
{"id":"backup-task-20240307-001","resourceType":"SDDC_MANAGER","status":"RUNNING","startTime":"2024-03-07T14:32:15Z","estimatedRemainingTime":"PT45M","progress":0}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` or `json.decoder.JSONDecodeError` | Check that python3 is installed. Then run the token request above on its own and check that it returns JSON with an `accessToken` (don't print the token). |
    | `401 Unauthorized` | Check that the token is set with `[ -n "$TOKEN" ] && echo "TOKEN is set"` (don't print the token), and that the user name and password are correct. |
**VCF Compatibility Matrix Check**

Before upgrading, verify the target version combination is supported:

- VMware Cloud Foundation Release Notes for the target VCF version
- VMware Product Interoperability Matrix: confirm ESXi, NSX-T, and vCenter version combinations
- Check that the target HCX version is compatible with the target VCF version

## ESXi Upgrade via vSphere Lifecycle Manager

For EVS environments, ESXi upgrades go through vSphere Lifecycle Manager (vLCM) inside vCenter, not SDDC Manager UI directly. SDDC Manager triggers the vLCM workflow as part of the VCF upgrade bundle, but the actual host remediation is visible in vCenter.

**Check current ESXi version across all hosts:**

```powershell
$cred = Get-Credential   # asks for the user name and password
Connect-VIServer -Server vcenter.vcf.internal -Credential $cred

Get-VMHost | Select Name, Version, Build, `
  @{N="LicenseKey";E={$_.LicenseKey}} | Sort Version
```

**Check vLCM baseline compliance:**

```powershell
$cluster = Get-Cluster -Name "EVS-Management-Cluster"

Get-VMHost -Location $cluster | ForEach-Object {
    $h = $_
    $compliance = ($h | Get-Compliance)
    [PSCustomObject]@{
        Host = $h.Name
        Version = $h.Version
        ComplianceStatus = $compliance.Status
    }
}
```

**Trigger remediation for a host via PowerCLI:**


!!! danger "Update command removed"
    The old command applied an update baseline to a host **without asking**. It also used PowerShell's reserved name `$host`, so it may have failed. A note on this site's ESXi deploy page says baselines **can't patch vSphere 9.x hosts**. If an update may have started, don't stop, repeat or undo it. Don't restart the host or change maintenance mode. Check the host and its VMs in vCenter, and contact Broadcom support and AWS support. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom or AWS guide.

**Let SDDC Manager run host updates.** If one host failed and SDDC Manager or Broadcom support tells you to retry it, follow their steps for your exact version. Get approval, and check vSAN health and backups first.


SDDC Manager typically invokes remediation automatically as part of the VCF upgrade workflow. Only run manual remediation if directed by SDDC Manager or if a host failed automatic remediation and you need to retry a single host.

## HCX Version Upgrade

You are responsible for patching, updating and upgrading the VCF software in an EVS environment, including integrated solutions such as VMware HCX; Amazon EVS does not upgrade HCX for you ([Update and upgrade](https://docs.aws.amazon.com/evs/latest/userguide/evs-lifecycle-mgmt.html)). Upgrade the EVS-side HCX Cloud Manager and the on-premises HCX Manager so they stay on matching versions.

**Check current HCX version (both sides):**

```bash
HCX_ONPREM="https://hcx-onprem.corp.local"
HCX_EVS="https://hcx-cloud.vcf.internal"
CA_ONPREM=/path/to/hcx-onprem-ca.pem   # the CA certificate for each HCX Manager. Never skip the check with -k
CA_EVS=/path/to/hcx-evs-ca.pem
read -rsp 'On-prem HCX admin password: ' HCX_ONPREM_PASS; echo   # typed, not saved in shell history
read -rsp 'EVS HCX admin password: ' HCX_EVS_PASS; echo

echo "On-prem HCX:"
curl -s --cacert "$CA_ONPREM" -K <(printf 'user = "admin:%s"\n' "$HCX_ONPREM_PASS") "${HCX_ONPREM}/hybridity/api/about" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"  Version: {d.get('version','unknown')}\")"

echo "EVS HCX Cloud:"
curl -s --cacert "$CA_EVS" -K <(printf 'user = "admin:%s"\n' "$HCX_EVS_PASS") "${HCX_EVS}/hybridity/api/about" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"  Version: {d.get('version','unknown')}\")"
```


```text title="Expected output"
On-prem HCX:
  Version: 4.8.2.1
EVS HCX Cloud:
  Version: 4.8.2.1
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to hcx-onprem.corp.local port 443: Name or service not known` | Verify DNS resolution for the HCX hostnames or update `/etc/hosts` with correct IP mappings. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: error (at <stdin>:1): Invalid JSON text at line 1` | Confirm `$HCX_PASS` is set correctly and the HCX API endpoint is responding with valid JSON (check credentials and network connectivity). |
Both sides must run the same major HCX version. After you upgrade one side, upgrade the other before using HCX for migrations.

**Upgrade on-prem HCX Manager:**

1. HCX Manager UI → Summary → Updates → Check for Updates
2. Download and apply the update
3. HCX Manager reboots (~20-30 min)
4. HCX Manager UI → Interconnect → Service Mesh → verify links are green
5. If service mesh appliances need updating: Interconnect → Service Mesh → Update (per mesh)

## SDDC Manager Lifecycle

```bash
# Access SDDC Manager
# URL: https://sddc-manager.vcf.internal
# Credentials: from the Secrets Manager secret listed in get-environment (environment.credentials[].secretArn)

# Check for available upgrade bundles
# SDDC Manager UI → Lifecycle Management → Bundle Management → Download Available Bundles

# Trigger upgrade workflow
# SDDC Manager UI → Lifecycle Management → Upgrade
#   Select target VCF version → run precheck → schedule → execute

# Monitor upgrade progress
# SDDC Manager → Lifecycle Management → Upgrade → running workflow task
# Takes: 4-8 hours for full stack (all components)
```

## Rollback Considerations

VCF component upgrades are generally not rollbackable. This applies especially to NSX-T and ESXi upgrades, which modify kernel-level components that cannot be downgraded via software. Plan accordingly:

**Management VM Snapshots (before each component upgrade)**

Before upgrading each component, snapshot the management VMs:

```powershell
$mgmtVMs = @("vcenter", "sddc-manager", "nsx-manager-01", "nsx-manager-02", "nsx-manager-03")

foreach ($vmName in $mgmtVMs) {
    $vm = Get-VM -Name $vmName -ErrorAction SilentlyContinue
    if ($vm) {
        New-Snapshot -VM $vm -Name "pre-upgrade-$(Get-Date -Format yyyy-MM-dd)" `
          -Description "Snapshot before VCF upgrade" -Confirm:$false
        Write-Output "Snapshot created for $vmName"
    }
}
```

!!! danger "Bulk delete removed: it checked every VM, not just the five above"
    Don't delete snapshots in bulk, or just because of their age or name. Check each one with the app and backup teams, make sure no backup or other job needs it, and check free space. Combining a snapshot needs free space, so deleting one on a full datastore can make things worse. If space is low, get help from the storage and VMware teams first. Then use [the safe steps for one snapshot](../../../../virtualization/vmware/products/powercli/operations/procedures.md#remove-one-snapshot). This is a general safety rule, not a vendor procedure.

**What can be rolled back:**

- vCenter Server: if snapshot was taken before upgrade, the snapshot can be reverted. Note that reverting vCenter to a snapshot while ESXi hosts are already on a newer version will create a version mismatch — only do this if the ESXi upgrade has not yet started.
- SDDC Manager: can be reverted to snapshot in isolation if the upgrade failed before vCenter began.

**What cannot be rolled back:**

- ESXi: no downgrade path exists once a host has been remediated to a new version. The only recovery for a failed ESXi upgrade is to re-image the host (which requires removing and re-adding the host to the EVS cluster).
- NSX-T: NSX-T provides no in-place downgrade. If a manager upgrade fails mid-way, VMware Support must assist with recovery.

## Version Compatibility Matrix

Versions that Amazon EVS supports, from [Supported VCF versions and instance types](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html) (checked 2026-11-26). Amazon EVS never offered VCF 5.1, 5.0 or 4.5. For the vCenter and NSX builds in each VCF release, use the Broadcom VCF release notes (Bill of Materials).

| VCF Version | Deployment mode (API `vcfVersion`) | ESX builds on EVS | Instance types |
|---|---|---|---|
| VCF 5.2.1 | EVS-deployed (`VCF-5.2.1`, restricted: request access) | Default ESXi-8.0U3b-24280767 | i4i.metal, i7i.metal-24xl |
| VCF 5.2.2 | EVS-deployed (`VCF-5.2.2`) | Default ESXi-8.0U3g-24859861 (ESXi 8.0 U3b to U3k selectable) | i4i.metal, i7i.metal-24xl, i7i.metal-48xl |
| VCF 9.0 | Self-deployed (`SELF_DEPLOYED`), since 2026-07-06 | ESX 9.0.2.0 to 9.1.1.0 | i4i.metal, i7i.metal-24xl/-48xl, r7i.metal-24xl/-48xl |
| VCF 9.1 (incl. 9.1.1) | Self-deployed (`SELF_DEPLOYED`), since 2026-07-06 | ESX 9.0.2.0 to 9.1.1.0 | i4i.metal, i7i.metal-24xl/-48xl, r7i.metal-24xl/-48xl |

!!! note "VCF 9.x and r7i.metal are now supported"
    Amazon EVS added VCF 9.0 and 9.1 on 2026-07-06 ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/07/amazon-evs-vcf9/)) and the diskless r7i.metal-24xl/-48xl types for VCF 9.x, with external principal storage such as Amazon FSx for NetApp ONTAP and the EVS Deployment Orchestrator (EDO), on 2026-11-17 ([AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/amazon-evs-r7i-agent-skill-support/)). Most procedures on this page were written for EVS-deployed VCF 5.2.x; in Self-deployed mode you install and lifecycle VCF 9.x yourself. In EVS-deployed environments you must upgrade NSX outside of SDDC Manager ([Update and upgrade](https://docs.aws.amazon.com/evs/latest/userguide/evs-lifecycle-mgmt.html)).

Always verify the VMware Product Interoperability Matrix before upgrading EVS components.

---

## See also

- [Amazon EVS — Health Checks](../health-checks/)
- [Amazon EVS — Common Issues](../../troubleshooting/common-issues/)
- [Amazon EVS — Procedures](../procedures/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
