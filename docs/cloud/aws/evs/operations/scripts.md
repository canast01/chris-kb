---
tags:
  - aws
  - operations
description: "Operational scripts for EVS: daily health check, host add/remove workflow, vSAN capacity report, HCX migration status tracker, safe host removal, VCF..."
---
# Amazon EVS — Scripts

<div class="kb-summary">
Operational scripts for EVS: daily health check, host add/remove workflow, vSAN capacity report, HCX migration status tracker, safe host removal, VCF password rotation, and capacity reporting.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Scripts](../../../../assets/cloud-aws-evs-operations-scripts.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## health-check.sh

!!! danger "Don't use the old health check"
    In a test with fake **healthy** results, it crashed before it finished its checks. It
    also skipped certificate checks for NSX and put the password in the command. If the
    password may have been exposed, have it replaced. The script has been removed, and
    **there's no tested replacement yet**.

Sign in with approved read-only access, check the AWS account and Region, then run:

```text
aws evs get-environment --environment-id <environment-id>
aws evs list-environment-hosts --environment-id <environment-id>
```

1. Check that both commands worked, and that you're looking at the **right environment**.
2. Compare **every host** with your approved list. **An error, empty list or missing host
   doesn't mean healthy.** Check that nothing was cut short.
3. Check vCenter, vSAN and NSX with the guides for your versions. **AWS status alone
   doesn't prove they're healthy.**
4. Keep certificate checks on. Don't put passwords in commands.
5. If you can't check something, **don't approve the change**.

## vsan-capacity.ps1

```powershell
param(
    [string]$VCenter = $env:VCENTER_HOST,
    [string]$User    = "administrator@vsphere.local",
    [string]$Pass    = $env:VCENTER_PASSWORD
)

Connect-VIServer -Server $VCenter -User $User -Password $Pass -WarningAction SilentlyContinue | Out-Null

Get-Datastore -Name *vsan* | ForEach-Object {
    $ds = $_
    $usedGB = [math]::Round($ds.CapacityGB - $ds.FreeSpaceGB, 1)
    $usedPct = [math]::Round($usedGB / $ds.CapacityGB * 100, 1)
    $status = if ($usedPct -gt 80) { "WARN" } elseif ($usedPct -gt 70) { "INFO" } else { "OK" }
    [PSCustomObject]@{
        Datastore   = $ds.Name
        CapacityGB  = [math]::Round($ds.CapacityGB, 1)
        UsedGB      = $usedGB
        FreeGB      = [math]::Round($ds.FreeSpaceGB, 1)
        UsedPct     = "$usedPct%"
        Status      = $status
    }
} | Format-Table -AutoSize

Disconnect-VIServer -Confirm:$false | Out-Null
```

## hcx-status.sh

```bash
#!/bin/bash
HCX_IP="${HCX_MANAGER_IP:?Set HCX_MANAGER_IP}"
HCX_PASS="${HCX_PASSWORD:?Set HCX_PASSWORD}"

echo "=== HCX Service Mesh Status ==="
curl -sk -u "admin:$HCX_PASS" \
  "https://$HCX_IP/hybridity/api/interconnect/links" | \
  python3 -c "
import sys, json
data = json.load(sys.stdin)
for link in data.get('items', []):
    status = link.get('status', 'UNKNOWN')
    label = link.get('label', 'unknown')
    icon = '[OK]' if status == 'UP' else '[FAIL]'
    print(f'  {icon}  {label}: {status}')
"

echo ""
echo "=== HCX Version ==="
curl -sk -u "admin:$HCX_PASS" \
  "https://$HCX_IP/hybridity/api/about" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"  Version: {d.get('version','unknown')}\")"
```


```text title="Expected output"
=== HCX Service Mesh Status ===
  [OK]  Site-A-to-AWS-Link: UP
  [OK]  AWS-to-Site-B-Link: UP
  [FAIL]  DR-Failover-Link: DOWN
  [OK]  Replication-Channel-01: UP

=== HCX Version ===
  Version: 4.8.2.1234567
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `bash: HCX_MANAGER_IP: parameter null or not set` | Export the environment variables before running the script: `export HCX_MANAGER_IP=<ip> HCX_PASSWORD=<password>`. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify HCX API is responding by testing `curl -sk -u "admin:$HCX_PASS" "https://$HCX_IP/hybridity/api/about"` directly; the endpoint may be unavailable or authentication may have failed. |
## host-remove.sh

Automates the safe host removal sequence. Refuses to proceed if vSAN has outstanding resync data.

```bash
#!/bin/bash
set -euo pipefail

ENV_ID="${EVS_ENV_ID:?Set EVS_ENV_ID}"
HOST_NAME="${EVS_HOST_NAME:?Set EVS_HOST_NAME (EVS hostName of the host to remove)}"
VCENTER="${VCENTER_HOST:?Set VCENTER_HOST}"
VCENTER_USER="${VCENTER_USER:-administrator@vsphere.local}"
VCENTER_PASS="${VCENTER_PASSWORD:?Set VCENTER_PASSWORD}"
ESXI_HOST="${ESXI_HOSTNAME:?Set ESXI_HOSTNAME (FQDN of the host to remove)}"
CLUSTER_NAME="${CLUSTER_NAME:-EVS-Management-Cluster}"

check_bytes_to_sync() {
  pwsh -NonInteractive -Command "
    Connect-VIServer -Server '${VCENTER}' -User '${VCENTER_USER}' -Password '${VCENTER_PASS}' -WarningAction SilentlyContinue | Out-Null
    \$cluster = Get-Cluster -Name '${CLUSTER_NAME}'
    \$resync = Get-VsanResyncDashboard -Cluster \$cluster
    Write-Output \$resync.BytesToSync
    Disconnect-VIServer -Confirm:\$false | Out-Null
  " 2>/dev/null
}

enter_maintenance_mode() {
  echo "  Putting ${ESXI_HOST} into maintenance mode with vSAN full data evacuation..."
  pwsh -NonInteractive -Command "
    Connect-VIServer -Server '${VCENTER}' -User '${VCENTER_USER}' -Password '${VCENTER_PASS}' -WarningAction SilentlyContinue | Out-Null
    Set-VMHost -VMHost '${ESXI_HOST}' -State Maintenance -Evacuate \$true -Confirm:\$false | Out-Null
    Write-Output 'Maintenance mode requested.'
    Disconnect-VIServer -Confirm:\$false | Out-Null
  "
}

poll_bytes_to_sync() {
  local max_wait=7200
  local elapsed=0
  local interval=60
  echo "  Polling vSAN BytesToSync (timeout: ${max_wait}s)..."
  while [[ $elapsed -lt $max_wait ]]; do
    local bts
    bts=$(check_bytes_to_sync)
    echo "    [$(date +%T)] BytesToSync=${bts}"
    if [[ "$bts" == "0" ]]; then
      echo "  vSAN evacuation complete."
      return 0
    fi
    sleep $interval
    elapsed=$((elapsed + interval))
  done
  echo "  ERROR: vSAN evacuation did not complete within ${max_wait}s. Aborting."
  return 1
}

verify_host_gone() {
  local max_wait=1800
  local elapsed=0
  local interval=30
  echo "  Waiting for host to disappear from EVS host list..."
  while [[ $elapsed -lt $max_wait ]]; do
    local state
    state=$(aws evs list-environment-hosts --environment-id "$ENV_ID" \
      --query "environmentHosts[?hostName=='${HOST_NAME}' && hostState!='DELETED'].hostState" --output text 2>/dev/null)
    if [[ -z "$state" ]]; then
      echo "  Host ${HOST_NAME} is no longer in the host list."
      return 0
    fi
    echo "    [$(date +%T)] Host state: ${state}"
    sleep $interval
    elapsed=$((elapsed + interval))
  done
  echo "  WARNING: Host did not disappear within ${max_wait}s."
  return 1
}

echo "=== EVS Host Removal: ${HOST_NAME} ==="
echo ""

echo "[Step 1] Pre-check: verifying minimum host count..."
HOST_COUNT=$(aws evs list-environment-hosts --environment-id "$ENV_ID" \
  --query 'length(environmentHosts)' --output text)
if [[ "$HOST_COUNT" -le 4 ]]; then
  echo "  ERROR: Only ${HOST_COUNT} host(s) in cluster. Cannot remove — keep at least 4 (VCF/vSAN quorum)."
  exit 1
fi
echo "  Host count: ${HOST_COUNT} (will be $((HOST_COUNT - 1)) after removal — OK)"

echo ""
echo "[Step 2] Pre-check: verifying vSAN BytesToSync is 0..."
BTS=$(check_bytes_to_sync)
if [[ "$BTS" != "0" ]]; then
  echo "  ERROR: vSAN BytesToSync=${BTS}. Cluster has outstanding resync data."
  echo "  Wait for vSAN to finish resyncing before removing a host."
  exit 1
fi
echo "  BytesToSync=0 — vSAN is healthy."

echo ""
echo "[Step 3] Entering maintenance mode with vSAN full data evacuation..."
enter_maintenance_mode

echo ""
echo "[Step 4] Waiting for vSAN evacuation to complete..."
poll_bytes_to_sync

echo ""
echo "[Step 5] Deleting host via AWS EVS API (decommission it in SDDC Manager first)..."
aws evs delete-environment-host \
  --environment-id "$ENV_ID" \
  --host-name "$HOST_NAME"
echo "  delete-environment-host submitted."

echo ""
echo "[Step 6] Waiting for host to be removed from EVS list..."
verify_host_gone

echo ""
echo "[Step 7] Remaining hosts in cluster:"
aws evs list-environment-hosts --environment-id "$ENV_ID" \
  --query 'environmentHosts[*].[hostName,hostState]' --output table

echo ""
echo "=== Host removal complete ==="
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/evs-env-delete-host.html
(the script prints each step; during deletion hostState shows DELETING, then the host
 disappears or shows DELETED; the final table lists the remaining hostName/hostState rows)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Only 4 host(s) in cluster. Cannot remove — keep at least 4 (VCF/vSAN quorum).` | Add a host first; EVS-deployed environments start with the four hosts VCF needs for vSAN quorum ([Size your environment](https://docs.aws.amazon.com/evs/latest/userguide/plan-sizing.html)). |
    | `ERROR: vSAN BytesToSync=2147483648. Cluster has outstanding resync data.` | Wait for vSAN rebalancing to complete by monitoring the cluster health in vCenter before retrying the removal. |
    | `Connect-VIServer : Cannot find a vCenter Server system at '${VCENTER}'.` | Verify the VCENTER_HOST environment variable is set to a valid vCenter hostname/IP and is reachable from the host running this script. |
## vcf-password-rotate.sh

**Don't use saved copies of the old script.**


!!! danger "Script that asked to change every password removed"
    The old script listed stored logins, then **asked SDDC Manager to change every password without checking with you first**. It would then list the logins again if the change finished. Stop automation that uses it **before its next run**. If it's already running, **don't stop it suddenly**. It also put a **password in the command** and skipped the certificate check. If a real password was used, tell the security team. The response **might include passwords**, even if a command only shows some of it. We haven't confirmed this, so **treat the whole response as secret**. If anyone fetched it, **contact the security team straight away**. Don't run the command again, or copy or share the output. Let them lead on any password changes with the VMware team and support. If a password change was sent, check SDDC Manager, sign-in, backups and monitoring. **Don't try again, stop it suddenly, restart SDDC Manager or update passwords by hand.** Keep any open admin session open, and contact Broadcom support. For EVS, contact AWS support too. If people or services have lost access, treat it as an outage. Follow the [safe password change plan](procedures.md#plan-a-password-change-safely). This is general safety guidance. It wasn't checked against a VMware or AWS guide.

## evs-capacity-report.sh

Generates a consolidated capacity report covering AWS host inventory, vSAN storage, and VM density.

```bash
#!/bin/bash
set -euo pipefail

ENV_ID="${EVS_ENV_ID:?Set EVS_ENV_ID}"
VCENTER="${VCENTER_HOST:?Set VCENTER_HOST}"
VCENTER_USER="${VCENTER_USER:-administrator@vsphere.local}"
VCENTER_PASS="${VCENTER_PASSWORD:?Set VCENTER_PASSWORD}"
CLUSTER_NAME="${CLUSTER_NAME:-EVS-Management-Cluster}"
WARN_THRESHOLD=80
REPORT_DATE=$(date +%F)

print_section() {
  echo ""
  echo "================================================================"
  echo "  $1"
  echo "================================================================"
}

get_aws_hosts() {
  aws evs list-environment-hosts --environment-id "$ENV_ID" \
    --query 'environmentHosts[*].[hostName,instanceType,hostState]' \
    --output table
}

get_vsan_capacity() {
  pwsh -NonInteractive -Command "
    Connect-VIServer -Server '${VCENTER}' -User '${VCENTER_USER}' -Password '${VCENTER_PASS}' -WarningAction SilentlyContinue | Out-Null
    Get-Datastore -Name '*vsan*' | ForEach-Object {
      \$ds = \$_
      \$usedGB = [math]::Round(\$ds.CapacityGB - \$ds.FreeSpaceGB, 1)
      \$usedPct = [math]::Round(\$usedGB / \$ds.CapacityGB * 100, 1)
      \$freeGB = [math]::Round(\$ds.FreeSpaceGB, 1)
      \$headroomGB = [math]::Round(\$ds.CapacityGB * (1 - ${WARN_THRESHOLD}/100), 1)
      \$status = if (\$usedPct -gt ${WARN_THRESHOLD}) { 'WARN' } elseif (\$usedPct -gt 70) { 'INFO' } else { 'OK' }
      Write-Output \"  Datastore : \$(\$ds.Name)\"
      Write-Output \"  Capacity  : \$([math]::Round(\$ds.CapacityGB,1)) GB\"
      Write-Output \"  Used      : \${usedGB} GB (\${usedPct}%)\"
      Write-Output \"  Free      : \${freeGB} GB\"
      Write-Output \"  Headroom  : \${headroomGB} GB at ${WARN_THRESHOLD}% threshold\"
      Write-Output \"  Status    : \${status}\"
    }
    Disconnect-VIServer -Confirm:\$false | Out-Null
  " 2>/dev/null
}

get_vm_count_per_host() {
  pwsh -NonInteractive -Command "
    Connect-VIServer -Server '${VCENTER}' -User '${VCENTER_USER}' -Password '${VCENTER_PASS}' -WarningAction SilentlyContinue | Out-Null
    Get-Cluster -Name '${CLUSTER_NAME}' | Get-VMHost | ForEach-Object {
      \$h = \$_
      \$vmCount = (Get-VM -Location \$h).Count
      \$cpuPct = [math]::Round(\$h.ExtensionData.Summary.QuickStats.OverallCpuUsage / (\$h.NumCpu * 1000) * 100, 1)
      \$memPct = [math]::Round(\$h.MemoryUsageGB / \$h.MemoryTotalGB * 100, 1)
      Write-Output \"  \$(\$h.Name)  VMs=\${vmCount}  CPU=\${cpuPct}%  MEM=\${memPct}%\"
    }
    Disconnect-VIServer -Confirm:\$false | Out-Null
  " 2>/dev/null
}

echo "=== EVS Capacity Report — ${REPORT_DATE} ==="
echo "  Environment: ${ENV_ID}"
echo "  vCenter: ${VCENTER}"

print_section "AWS Host Inventory"
get_aws_hosts

print_section "vSAN Storage Capacity"
get_vsan_capacity

print_section "VM Count and Resource Usage per Host"
get_vm_count_per_host

print_section "Report Complete"
echo "  Generated: $(date)"
```


```text title="Expected output"
=== EVS Capacity Report — 2024-01-15 ===
  Environment: evs-prod-us-east-1
  vCenter: vcenter.corp.internal

================================================================
  AWS Host Inventory
================================================================

(host inventory output varies: one row per host with a bare-metal instanceType such as
 i4i.metal and hostState CREATED; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html)

================================================================
  vSAN Storage Capacity
================================================================

  Datastore : vsanDatastore
  Capacity  : 2048.5 GB
  Used      : 1638.4 GB (80.0%)
  Free      : 410.1 GB
  Headroom  : 409.6 GB at 80% threshold
  Status    : WARN

================================================================
  VM Count and Resource Usage per Host
================================================================

  evs-host-01.aws.local  VMs=12  CPU=64.3%  MEM=78.2%
  evs-host-02.aws.local  VMs=11  CPU=58.9%  MEM=71.5%
  evs-host-03.aws.local  VMs=13  CPU=72.1%  MEM=82.6%

================================================================
  Report Complete
================================================================

  Generated: Mon Jan 15 14:32:47 UTC 2024
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to locate credentials. You can configure credentials by running "aws configure".` | Ensure AWS credentials are configured via `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |
    | `Connect-VIServer : Cannot find an overload for "Connect-VIServer" and the argument count: "6".` | Verify PowerShell Core (pwsh) is installed; if using Windows PowerShell, replace `pwsh` with `powershell` in the script. |
    | `The term 'pwsh' is not recognized as the name of a cmdlet, function, script file, or operable program.` | Install PowerShell Core with `apt-get install -y powershell` (Linux) or download from Microsoft's GitHub releases. |
---

## See also

- [Amazon EVS — CLI Reference](../cli-reference/)
- [Amazon EVS — Procedures](../procedures/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
